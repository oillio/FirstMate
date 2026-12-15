//! Reader for the SocketCAN `candump -l` log format (ADR-0007).
//!
//! One line holds: `(<seconds>.<micros>) <interface> <CAN ID>#<data hex>`.
//! The reader keeps the raw frame. It does not decode. It reads plain text.
//! Decompress a closed hourly file before you read it, for example with
//! `zcat file.log.gz | dp-replay -`.
//!
//! A bad line gives an error with its line number. The reader then goes on
//! with the next line. The caller counts the errors. A lost frame is never
//! silent.

use std::io::BufRead;

/// One raw CAN frame from a log.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct CanFrame {
    /// Time stamp of the log line, in microseconds since the Unix epoch.
    pub timestamp_us: u64,
    /// Interface name from the log, for example `can0`.
    pub interface: String,
    /// 29-bit extended CAN ID.
    pub can_id: u32,
    /// Payload, 0 to 8 bytes.
    pub data: Vec<u8>,
}

/// NMEA 2000 header fields from a 29-bit CAN ID (ISO 11783-3).
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct N2kHeader {
    /// Priority, 0 to 7.
    pub priority: u8,
    /// Parameter group number.
    pub pgn: u32,
    /// Source address.
    pub source: u8,
    /// Destination address. 255 for a broadcast PGN.
    pub destination: u8,
}

impl CanFrame {
    /// Split the CAN ID into the NMEA 2000 header fields.
    pub fn n2k_header(&self) -> N2kHeader {
        let id = self.can_id;
        let priority = ((id >> 26) & 0x7) as u8;
        let data_page = (id >> 24) & 0x1;
        let pdu_format = (id >> 16) & 0xFF;
        let pdu_specific = (id >> 8) & 0xFF;
        let source = (id & 0xFF) as u8;
        if pdu_format < 240 {
            // PDU1: the PS byte is the destination address.
            N2kHeader {
                priority,
                pgn: (data_page << 16) | (pdu_format << 8),
                source,
                destination: pdu_specific as u8,
            }
        } else {
            // PDU2: the PS byte is part of the PGN. Broadcast.
            N2kHeader {
                priority,
                pgn: (data_page << 16) | (pdu_format << 8) | pdu_specific,
                source,
                destination: 255,
            }
        }
    }
}

/// Why a log line was not accepted.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum ParseErrorKind {
    /// The line does not match `(ts) iface id#data`.
    Malformed,
    /// The time stamp is not `<seconds>.<micros>`.
    BadTimestamp,
    /// The CAN ID is not hex, or is too long.
    BadId,
    /// A standard 11-bit frame. NMEA 2000 uses 29-bit IDs only.
    NotExtendedId,
    /// A remote frame or a CAN FD frame. NMEA 2000 uses neither.
    UnsupportedFrameKind,
    /// The data is not an even number of hex digits, or is longer than 8 bytes.
    BadData,
    /// The line is not valid UTF-8 text. The reader goes on.
    BadText,
    /// A CAN error frame (error flag in the ID). It is bus health data, not a message.
    ErrorFrame,
    /// The extended data page bit is set. This is not NMEA 2000.
    NotNmea2000,
    /// The last line has no end of line. The file may be cut short.
    Truncated,
    /// The read failed (for example a disk error). The reader stops after this error.
    ReadFailed(String),
}

/// A rejected log line, with its line number (counted from 1).
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct ParseError {
    /// Line number in the input.
    pub line: u64,
    /// Reason.
    pub kind: ParseErrorKind,
}

/// The reader stops after this many invalid lines in a row.
const MAX_BAD_TEXT_RUN: u32 = 100;

/// Reads frames from a `candump -l` log. It is an iterator.
pub struct CandumpReader<R> {
    input: R,
    line_no: u64,
    buf: String,
    done: bool,
    bad_text_run: u32,
}

impl<R: BufRead> CandumpReader<R> {
    /// Wrap a buffered reader.
    pub fn new(input: R) -> Self {
        Self {
            input,
            line_no: 0,
            buf: String::new(),
            done: false,
            bad_text_run: 0,
        }
    }
}

impl<R: BufRead> Iterator for CandumpReader<R> {
    type Item = Result<CanFrame, ParseError>;

    fn next(&mut self) -> Option<Self::Item> {
        loop {
            if self.done {
                return None;
            }
            self.buf.clear();
            self.line_no += 1;
            let line = self.line_no;
            match self.input.read_line(&mut self.buf) {
                Ok(0) => return None,
                Ok(_) => self.bad_text_run = 0,
                Err(e) if e.kind() == std::io::ErrorKind::InvalidData => {
                    // read_line has used the bytes of the bad line. Go on.
                    // A reader that gives this error for ever must not loop for ever.
                    self.bad_text_run += 1;
                    if self.bad_text_run > MAX_BAD_TEXT_RUN {
                        self.done = true;
                        return Some(Err(ParseError {
                            line,
                            kind: ParseErrorKind::ReadFailed(
                                "too many invalid lines in a row".to_string(),
                            ),
                        }));
                    }
                    return Some(Err(ParseError {
                        line,
                        kind: ParseErrorKind::BadText,
                    }));
                }
                Err(e) => {
                    self.done = true;
                    return Some(Err(ParseError {
                        line,
                        kind: ParseErrorKind::ReadFailed(e.to_string()),
                    }));
                }
            }
            let unterminated = !self.buf.ends_with('\n');
            let text = self.buf.trim();
            if text.is_empty() || text.starts_with('#') {
                continue;
            }
            let parsed = parse_line(text);
            // A last line with no end of line may be cut short. Do not trust it.
            if unterminated && parsed.is_ok() {
                self.done = true;
                return Some(Err(ParseError {
                    line,
                    kind: ParseErrorKind::Truncated,
                }));
            }
            return Some(parsed.map_err(|kind| ParseError { line, kind }));
        }
    }
}

/// Parse one non-empty log line.
pub fn parse_line(text: &str) -> Result<CanFrame, ParseErrorKind> {
    let mut parts = text.split_whitespace();
    let (ts, interface, frame) = match (parts.next(), parts.next(), parts.next(), parts.next()) {
        (Some(a), Some(b), Some(c), None) => (a, b, c),
        _ => return Err(ParseErrorKind::Malformed),
    };
    let timestamp_us = parse_timestamp(ts)?;
    let (id_text, data_text) = frame.split_once('#').ok_or(ParseErrorKind::Malformed)?;
    if data_text.starts_with('#') || data_text.starts_with('R') || data_text.starts_with('r') {
        return Err(ParseErrorKind::UnsupportedFrameKind);
    }
    if id_text.len() == 3 {
        return Err(ParseErrorKind::NotExtendedId);
    }
    if id_text.len() != 8 {
        return Err(ParseErrorKind::BadId);
    }
    let can_id = u32::from_str_radix(id_text, 16).map_err(|_| ParseErrorKind::BadId)?;
    if can_id & 0x2000_0000 != 0 {
        return Err(ParseErrorKind::ErrorFrame);
    }
    if can_id > 0x1FFF_FFFF {
        return Err(ParseErrorKind::BadId);
    }
    if can_id & 0x0200_0000 != 0 {
        return Err(ParseErrorKind::NotNmea2000);
    }
    let data = parse_hex(data_text)?;
    Ok(CanFrame {
        timestamp_us,
        interface: interface.to_string(),
        can_id,
        data,
    })
}

fn parse_timestamp(ts: &str) -> Result<u64, ParseErrorKind> {
    let inner = ts
        .strip_prefix('(')
        .and_then(|t| t.strip_suffix(')'))
        .ok_or(ParseErrorKind::BadTimestamp)?;
    let (secs, frac) = inner.split_once('.').ok_or(ParseErrorKind::BadTimestamp)?;
    if frac.len() != 6 || !frac.bytes().all(|b| b.is_ascii_digit()) {
        return Err(ParseErrorKind::BadTimestamp);
    }
    let secs: u64 = secs.parse().map_err(|_| ParseErrorKind::BadTimestamp)?;
    let micros: u64 = frac.parse().map_err(|_| ParseErrorKind::BadTimestamp)?;
    secs.checked_mul(1_000_000)
        .and_then(|s| s.checked_add(micros))
        .ok_or(ParseErrorKind::BadTimestamp)
}

fn parse_hex(text: &str) -> Result<Vec<u8>, ParseErrorKind> {
    if !text.len().is_multiple_of(2) || text.len() > 16 || !text.is_ascii() {
        return Err(ParseErrorKind::BadData);
    }
    text.as_bytes()
        .chunks(2)
        .map(|pair| {
            let s = std::str::from_utf8(pair).map_err(|_| ParseErrorKind::BadData)?;
            u8::from_str_radix(s, 16).map_err(|_| ParseErrorKind::BadData)
        })
        .collect()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn parses_a_normal_line() {
        let f = parse_line("(1609459200.123456) can0 09F80100#0102030405060708").unwrap();
        assert_eq!(f.timestamp_us, 1_609_459_200_123_456);
        assert_eq!(f.interface, "can0");
        assert_eq!(f.can_id, 0x09F8_0100);
        assert_eq!(f.data, vec![1, 2, 3, 4, 5, 6, 7, 8]);
    }

    #[test]
    fn header_pdu2_broadcast() {
        // PGN 130306 (0x1FD02) from source 0x23, priority 2.
        let f = CanFrame {
            timestamp_us: 0,
            interface: "can0".into(),
            can_id: (2 << 26) | (1 << 24) | (0xFD << 16) | (0x02 << 8) | 0x23,
            data: vec![],
        };
        let h = f.n2k_header();
        assert_eq!(
            (h.priority, h.pgn, h.source, h.destination),
            (2, 0x1FD02, 0x23, 255)
        );
    }

    #[test]
    fn header_pdu1_destination() {
        // PGN 60928 (0xEE00) to destination 0xFF from source 0x05, priority 6.
        let f = CanFrame {
            timestamp_us: 0,
            interface: "can0".into(),
            can_id: (6 << 26) | (0xEE << 16) | (0xFF << 8) | 0x05,
            data: vec![],
        };
        let h = f.n2k_header();
        assert_eq!(
            (h.priority, h.pgn, h.source, h.destination),
            (6, 60928, 5, 255)
        );
    }

    #[test]
    fn empty_data_is_allowed() {
        assert!(
            parse_line("(1.000000) can0 09F80100#")
                .unwrap()
                .data
                .is_empty()
        );
    }

    #[test]
    fn rejects_bad_lines() {
        use ParseErrorKind::*;
        assert_eq!(parse_line("garbage"), Err(Malformed));
        assert_eq!(parse_line("(1.0) can0 09F80100#00"), Err(BadTimestamp));
        assert_eq!(parse_line("1.000000 can0 09F80100#00"), Err(BadTimestamp));
        assert_eq!(parse_line("(1.000000) can0 123#00"), Err(NotExtendedId));
        assert_eq!(parse_line("(1.000000) can0 09F8010#00"), Err(BadId));
        assert_eq!(parse_line("(1.000000) can0 ZZZZZZZZ#00"), Err(BadId));
        assert_eq!(parse_line("(1.000000) can0 80000000#00"), Err(BadId));
        assert_eq!(
            parse_line("(1.000000) can0 20000004#0000000000000000"),
            Err(ErrorFrame)
        );
        assert_eq!(parse_line("(1.000000) can0 0A000000#00"), Err(NotNmea2000));
        assert_eq!(
            parse_line("(1.000000) can0 09F80100#R"),
            Err(UnsupportedFrameKind)
        );
        assert_eq!(
            parse_line("(1.000000) can0 09F80100##1AA"),
            Err(UnsupportedFrameKind)
        );
        assert_eq!(parse_line("(1.000000) can0 09F80100#0"), Err(BadData));
        assert_eq!(parse_line("(1.000000) can0 09F80100#0G"), Err(BadData));
        assert_eq!(
            parse_line("(1.000000) can0 09F80100#000000000000000000"),
            Err(BadData)
        );
        assert_eq!(
            parse_line("(1.000000) can0 09F80100#00 extra"),
            Err(Malformed)
        );
    }

    #[test]
    fn reader_reports_bad_lines_with_numbers_and_continues() {
        let log =
            "# comment\n(1.000001) can0 09F80100#00\nbad line\n\n(1.000002) can0 09F80100#01\n";
        let items: Vec<_> = CandumpReader::new(log.as_bytes()).collect();
        assert_eq!(items.len(), 3);
        assert!(items[0].is_ok());
        assert_eq!(items[1].as_ref().unwrap_err().line, 3);
        assert_eq!(items[2].as_ref().unwrap().data, vec![1]);
    }

    #[test]
    fn invalid_utf8_is_an_error_and_the_reader_goes_on() {
        let bytes: &[u8] = b"(1.000001) can0 09F80100#00\n\xff\xfe\n(1.000002) can0 09F80100#01\n";
        let items: Vec<_> = CandumpReader::new(bytes).collect();
        assert_eq!(items.len(), 3);
        assert_eq!(items[1].as_ref().unwrap_err().kind, ParseErrorKind::BadText);
        assert!(items[2].is_ok());
    }

    #[test]
    fn a_reader_that_gives_invalid_data_for_ever_ends_the_reader_n1() {
        struct Bad;
        impl std::io::Read for Bad {
            fn read(&mut self, _: &mut [u8]) -> std::io::Result<usize> {
                Err(std::io::Error::new(std::io::ErrorKind::InvalidData, "bad"))
            }
        }
        let n = CandumpReader::new(std::io::BufReader::new(Bad)).count();
        assert_eq!(n as u32, MAX_BAD_TEXT_RUN + 1);
    }

    #[test]
    fn a_failing_read_ends_the_reader_after_one_error() {
        struct Failing;
        impl std::io::Read for Failing {
            fn read(&mut self, _: &mut [u8]) -> std::io::Result<usize> {
                Err(std::io::Error::other("disk error"))
            }
        }
        let mut r = CandumpReader::new(std::io::BufReader::new(Failing));
        assert!(matches!(
            r.next(),
            Some(Err(ParseError {
                kind: ParseErrorKind::ReadFailed(_),
                ..
            }))
        ));
        assert!(r.next().is_none());
    }

    #[test]
    fn a_last_line_without_end_of_line_is_flagged_not_used() {
        let log = "(1.000001) can0 09F80100#00\n(1.000002) can0 09F80100#0102";
        let items: Vec<_> = CandumpReader::new(log.as_bytes()).collect();
        assert_eq!(items.len(), 2);
        assert!(items[0].is_ok());
        assert_eq!(
            items[1].as_ref().unwrap_err().kind,
            ParseErrorKind::Truncated
        );
    }
}
