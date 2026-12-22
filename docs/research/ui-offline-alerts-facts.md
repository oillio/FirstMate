# Offline phone alerts: facts for ADR-0015

Status: DRAFT. Research input for [ADR-0015](../decisions/0015-user-interface-language.md) and OQ-CORE-7. It chooses nothing and recommends no option.

Author: Architect role, claude-sonnet-5-5, 15 Dec 2026. Issue 112. Part of the offline work of 15 Dec 2026 (O12).

## Rules for this file

- Each fact line has a source link. The date in the column "Read" is the date I read the source: 2026-12-15 for all lines.
- A fact with no source says `[VERIFY]`.
- Vendor documentation wins over a forum post (assumption L2). A forum post is a source only for a reported failure. It has the mark "forum".
- L1: "no internet" means the phone is on the boat Wi-Fi, the Wi-Fi has no route to the internet, and the phone has no mobile data.
- Versions: I did not test any phone. Each fact states what the source says, not what a device does. Where a source does not name a version, the line says so.

## Short answers

| Question | iOS | Android |
|---|---|---|
| Can a web app (PWA) alert with no internet? | Not through Web Push: it uses Apple's push service (F1, F2). A forum post reports a miss (F3). Local scheduled web notifications: no source (F6). | Not through Web Push when the browser's push service is out of reach [VERIFY] (F4). Local scheduled web notifications: the Chrome project ended its trial (F6). |
| Can a native app alert on a local network, no internet? | Yes, with the Local Push Connectivity API and an Apple entitlement (F10 to F12). | Yes, with its own foreground service holding a socket, if the user allows it (F20 to F24). |
| Can it sound on a silent phone? | Only with the Critical Alerts entitlement (F13 to F15). | Only with an alarm-style channel set up by the user, or an alarm app (F25 to F27, F31). |
| Do open-source apps already do this? | Yes: Home Assistant Companion (F30, F31). | Yes: Home Assistant Companion, ntfy (F30, F31, F32). |

## 1. Web app (PWA)

| ID | Fact | Source | Note |
|---|---|---|---|
| F1 | Web Push for Home Screen web apps starts in iOS and iPadOS 16.4. The web app must be added to the Home Screen. Safari tabs get no Web Push. | [WebKit blog, Web Push for Web Apps on iOS and iPadOS](https://webkit.org/blog/13878/web-push-for-web-apps-on-ios-and-ipados/) | The page is a 2023 announcement. [VERIFY] current iOS 26 behaviour. |
| F2 | "Web Push on iOS and iPadOS uses the same Apple Push Notification service that powers native push on all Apple devices." | Same page as F1 | So an iOS web app alert needs a route to Apple's service. [VERIFY] by test with no internet. |
| F3 | Forum: one developer reports that on iOS 17 or 18, with the phone in standby or the web app closed, the service worker did not receive the notification. No Apple reply. | [Apple Developer Forums, thread 765585](https://developer.apple.com/forums/thread/765585) | Forum report, 1 post, Oct 2024. It is the post that ADR-0015 cites. The post does not say whether the phone had internet. |
| F4 | A web app gets Web Push messages through a service worker and a push subscription. The subscription holds an endpoint of a push service. The browser vendor chooses the push service. | [MDN, Push API](https://developer.mozilla.org/en-US/docs/Web/API/Push_API) and [web.dev, push notifications overview](https://web.dev/articles/push-notifications-overview) | Neither page says that the push service must be reachable when the message is sent. The server of the web app sends the message to the push service, so the server needs a route to it. [VERIFY]: a push service on the boat network. |
| F5 | `showNotification()` on a service worker registration shows a notification without push code. It needs the permission and a secure context (HTTPS). Options include `requireInteraction` and `vibrate`. Option `silent: true` removes sound. | [MDN, ServiceWorkerRegistration.showNotification](https://developer.mozilla.org/en-US/docs/Web/API/ServiceWorkerRegistration/showNotification) | The page says nothing about iOS. A page that shows a notification this way must run, or a service worker must wake. What wakes a service worker with no push is [VERIFY]. |
| F6 | Notification Triggers (scheduled local web notifications): "The development of Notification Triggers API, part of Google's capabilities project, has ended." | [Chrome for Developers, Notification Triggers](https://developer.chrome.com/docs/web-platform/notification-triggers) | The page says it was not clear that Google could give "consistent and reliable experiences across platforms". No source found for iOS. [VERIFY] |
| F7 | The web page needs HTTPS for service workers and notifications (secure context). The boat network has no public certificate authority route. | F5 for the secure context rule | Whether a local certificate works for a web app on iOS and Android is [VERIFY]. This is a design problem, not a documented fact. |

Open: an installed web app can keep working offline with a service worker cache [VERIFY: no source read]. ADR-0015 states this as `[VERIFY]` too.

## 2. iOS native app

| ID | Fact | Source | Note |
|---|---|---|---|
| F10 | The Local Push Connectivity API "provides functionality similar to Apple Push Notification Service when access to the wider internet is unavailable". It suits "an iOS device [that] operates on a local, restricted network that doesn't have access to APNs". | [Apple, Local Push Connectivity](https://developer.apple.com/documentation/networkextension/local-push-connectivity) | Direct match for the boat case. |
| F11 | How it works: the app sets which Wi-Fi SSIDs apply. When the phone joins a matching SSID, the system starts the app extension. The provider "continues to run in the background, as long as the device joins the matching SSID". It keeps a connection to the server. On a message it shows a local notification, or tells the app (for a call alert). | Same page as F10 | Apple says to limit the extension to "delivering local notifications and CallKit alerts". |
| F12 | The app needs the Network Extension entitlement with the value `app-push-provider`. Apple issues it on request. | Same page as F10 | [VERIFY]: who Apple accepts for this entitlement, and the time to get it. The page does not give criteria. |
| F13 | Critical alerts: the system plays a sound "even when the app is locked, muted, or a person uses Do Not Disturb focus". The app can set a custom sound and volume. | [Apple, Critical Alerts entitlement](https://developer.apple.com/documentation/bundleresources/entitlements/com.apple.developer.usernotifications.critical-alerts) | The entitlement is `com.apple.developer.usernotifications.critical-alerts`. |
| F14 | The interruption level "critical" "bypasses the mute switch to play a sound. This interruption level requires an approved entitlement." The system shows it "even when Do Not Disturb is active". | [Apple, UNNotificationInterruptionLevel.critical](https://developer.apple.com/documentation/usernotifications/unnotificationinterruptionlevel/critical) | |
| F15 | Eligibility: no Apple page that I read gives criteria. A forum post reports that Apple refused an alarm-clock app with the words "this API is not designed for the use you've identified". Apple's own text says the level is for urgent information about health and public safety [VERIFY: the exact Apple page]. A third-party guide says health, safety, security and emergency. | [Apple Developer Forums, thread 690030](https://developer.apple.com/forums/thread/690030) (forum), [newly.app guide](https://newly.app/how-to/critical-alerts-entitlement) (third party) | [VERIFY] whether an anchor alarm qualifies. Only Apple can say. The request form is at [Apple, request form](https://developer.apple.com/contact/request/notifications-critical-alerts-entitlement/), which I did not read (login). |
| F16 | Time Sensitive notifications "can break through system controls such as Notification Summary and Focus". The user can turn the ability off. They do not bypass the mute switch. | [Apple, UNNotificationInterruptionLevel.timeSensitive](https://developer.apple.com/documentation/usernotifications/unnotificationinterruptionlevel/timesensitive) | "Do not bypass the mute switch" is not stated on that page: [VERIFY]. |
| F17 | A local notification with a time trigger stays scheduled "until its trigger condition is met, or you explicitly cancel it". The system delivers it when the app is not running. It needs the user's permission. | [Apple, Scheduling a notification locally](https://developer.apple.com/documentation/usernotifications/scheduling-a-notification-locally-from-your-app) and [Asking permission to use notifications](https://developer.apple.com/documentation/usernotifications/asking-permission-to-use-notifications) | A local timer works as a dead-man alert: the app schedules an alert and cancels it on each heartbeat. This idea is not in any source. [VERIFY] by test. Pending-notification count limit: [VERIFY]. |
| F18 | Without a special mode, an app that goes to the background "may be suspended again". Background modes let the system start or resume the app for specific events. | [Apple, About the background execution sequence](https://developer.apple.com/documentation/uikit/about-the-background-execution-sequence) | A plain WebSocket in a background app: no Apple source found that keeps it alive. [VERIFY] |
| F19 | Background (silent) remote notifications are "low priority", delivery is "not guarantee[d]", and Apple asks for no more than two or three per hour. | [Apple, Pushing background updates](https://developer.apple.com/documentation/usernotifications/pushing-background-updates-to-your-app) | Not a local-network path, but it shows why a silent wake is not an alarm path. |

## 3. Android native app

| ID | Fact | Source | Note |
|---|---|---|---|
| F20 | In Doze (screen off, unplugged, still) the system suspends network access, ignores wake locks, and defers standard alarms. `setAlarmClock()` alarms keep firing: "The system exits Doze shortly before those alarms fire." `setExactAndAllowWhileIdle()` alarms fire in Doze, but not more than once per nine minutes for each app. | [Android Developers, Doze and App Standby](https://developer.android.com/training/monitoring-device-state/doze-standby) | Doze applies to Android 6.0 and later. |
| F21 | App Standby does not apply to an app with a foreground service, or one that shows a notification the user sees. A foreground service is meant for tasks the user expects to run without interruption. | Same page as F20 | |
| F22 | The page says that if an app needs a persistent connection, use FCM "if possible". It lists "Safety app" as an acceptable use case to ask for a battery-optimisation exemption. | Same page as F20 | FCM needs internet. A local-only app cannot use it. The table row says "Safety app. Apps that keep their users and their families safe." Whether an anchor alarm app counts is [VERIFY]. |
| F23 | Foreground service types (Android 14 and later) must be declared. `connectedDevice` covers "network connection" to external devices. `specialUse` covers use cases that no other type covers. Google Play reviews a `specialUse` text. `dataSync` and `shortService` do not fit: `shortService` runs about 3 minutes. | [Android Developers, Foreground service types](https://developer.android.com/develop/background-work/services/fgs/service-types) | Which type suits a socket to a boat server is [VERIFY]. Apps outside Google Play (side-load, F-Droid) are not under Play review. |
| F24 | An app cannot start a foreground service from the background, except in listed cases. Listed cases include a high-priority FCM message, a boot-complete broadcast (with limits), and "The user turns off battery optimizations for your app". | [Android Developers, Restrictions on starting foreground services from the background](https://developer.android.com/develop/background-work/services/fgs/restrictions-bg-start) | A local-only app has no FCM. It must start the service while visible, or after boot, or hold the battery-optimisation exemption. |
| F25 | Full-screen intent: on Android 14 and later the default permission goes "only to apps that provide calling and alarm functionalities". On Google Play, the store revokes it for other apps. The user can revoke it in Settings. | [AOSP, Full-screen intent limits](https://source.android.com/docs/core/permissions/fsi-limits) | An alarm clock app qualifies. Whether an anchor alarm counts as an alarm function is [VERIFY]. |
| F26 | A notification channel can bypass Do Not Disturb "priority" mode only if the app has Do Not Disturb policy access, and only if the user did not change the channel. Otherwise "this value is only modifiable by the system and the notification ranker". | [Android Developers, NotificationChannel.setBypassDnd](https://developer.android.com/reference/android/app/NotificationChannel#setBypassDnd(boolean)) | The user sets the final result. |
| F27 | A channel has an `AudioAttributes` setting for its sound. | Same page as F26 | The page does not state that the alarm usage plays on a silent phone. F31 says that Home Assistant plays on the alarm stream. [VERIFY] |
| F28 | Android sends cleartext HTTP probes to known destinations (such as `connectivitycheck.gstatic.com`) to detect a captive portal. The page says this method can be unreliable. | [Android Developers, Captive portal API support](https://developer.android.com/about/versions/11/features/captive-portal) | The page is about captive portals. It does not say what the phone does when a probe fails. Whether the phone marks a local Wi-Fi as "no internet", and whether it then stays, leaves, or prefers another network, has no source in this file. [VERIFY] by test on current Android and on phone-maker builds. The phone must keep the boat Wi-Fi when it has no internet. |
| F29 | Phone-maker battery savers: Home Assistant tells users to "turn off battery optimization for the app, and disable any manufacturer power-saving mode". | [Home Assistant Companion, FAQ](https://companion.home-assistant.io/docs/troubleshooting/faqs/) | The list of makers and steps is on dontkillmyapp.com, which the FAQ names. I did not read it. [VERIFY] |

## 4. Open-source apps on a local network

| ID | Fact | Source | Note |
|---|---|---|---|
| F30 | Home Assistant Companion "Local Push" uses the WebSocket API "instead of Apple's Push Notification Service or Google's Firebase Cloud Messaging". On iOS it works only on the internal URL, with SSIDs set as internal. Android needs a persistent notification to keep the connection. Local Push needs server version 2021.6 or later. | [Home Assistant Companion, Local Push](https://companion.home-assistant.io/docs/notifications/notification-local) | The page does not say whether it works with no internet. |
| F31 | Home Assistant critical notifications: on iOS they "play a sound even if Do Not Disturb is enabled or the iPhone is muted". On Android, `priority: high` and `ttl: 0` make delivery quick. By default they do not override Do Not Disturb. A per-notification option `channel: alarm_stream` plays on the alarm stream. The page says this can "make the device ring even if on vibrate/silent ringer mode". | [Home Assistant Companion, Critical notifications](https://companion.home-assistant.io/docs/notifications/critical-notifications) | The iOS critical alert needs the entitlement, so Home Assistant holds it. The page does not mention the entitlement. |
| F32 | ntfy on Android: instant delivery uses a foreground service with a permanent notification. Without it, messages can be late by minutes or hours. Firebase is used only for the ntfy.sh host in the Google Play build. The F-Droid build uses no Firebase and always uses the foreground service. Each priority channel can be set to override Do Not Disturb. | [ntfy docs, Subscribe from phone](https://docs.ntfy.sh/subscribe/phone/) | This is a working design for Android with a self-hosted server and no Firebase. iOS with a self-hosted ntfy: not on this page. [VERIFY] |
| F33 | Signal K anchor alarm: the server watches the position. A notification then reaches the crew through plugins. For sound on the boat, the guide points to an audio plugin and to NMEA 2000 alarm devices. The iOS app WilhelmSK receives the alarm. | [Signal K server, Anchor Alarm guide](https://demo.signalk.org/documentation/Guides/Anchor_Alarm.html) | The search result did not show whether WilhelmSK works with no internet. [VERIFY] |
| F34 | Pushover and ntfy relays for Signal K exist. They send over the internet. | [signalk-pushover-notification-relay on npm](https://www.npmjs.com/package/signalk-pushover-notification-relay) | Not an offline path. Listed for completeness. |

Forum report, not a fact line: one Home Assistant user wrote that Android Local Push drops some time after the router loses its internet link. I saw this only in a search summary of a Home Assistant forum thread. I could not open the post. [VERIFY]. If true, it is the main failure mode for L1. A test on the boat network settles it.

## What changes in the ADR-0015 comparison

No recommendation. The table lists what each fact changes in a statement of ADR-0015.

| ADR-0015 statement | What the facts say | Effect |
|---|---|---|
| Context: a web app "works offline after its first load [VERIFY]" | No source read. | Stays `[VERIFY]`. |
| Context: iOS web-app notifications "come through the push service, which needs internet" | F1, F2 confirm that iOS Web Push uses Apple's push service. | Fact confirmed by a vendor source. The forum report (F3) stays a forum report. |
| Context: a native app can "keep a local network link without internet [VERIFY: background limits on iOS and Android]" | iOS: yes, by Local Push Connectivity (F10, F11), with an entitlement (F12). Android: yes, with a foreground service (F21, F23, F32), if the user allows it (F24, F29). A plain background socket on iOS: no source (F18). | Replace "[VERIFY]" by the two named mechanisms and their conditions. |
| Option A: "No reliable alert on a sleeping phone with no internet" | F2, F3 for iOS. F4 for Android: not settled. F6: no scheduled local web notification. | Holds for iOS. Android: unconfirmed with no push service route. |
| Option C: "local notifications and a local network link with no internet [VERIFY]" | iOS: yes, but only on named Wi-Fi SSIDs and with an Apple entitlement (F11, F12). Android: yes, with a foreground service (F32). | The word "[VERIFY]" can become two conditions: the iOS entitlement and the Android service. |
| Option C risk: "background limits ... can stop the app with no sign" | Confirmed as a risk on Android (F20, F24, F29). On iOS, Local Push Connectivity runs "as long as the device joins the matching SSID" (F11). A drop is possible when the phone leaves the SSID. | The risk stays. Add a link-lost sign in the app (a heartbeat). |
| Option E: the companion "receives an escalation on the boat network and sounds it" | The companion is a native app. It needs the iOS entitlements (F12, and F13 for sound on a muted phone) and an Android foreground service (F23). Sound on a muted phone needs a critical alert (iOS, F13 to F15) or an alarm channel the user sets (Android, F26, F31). | Add to the ADR: the iOS sound on a muted phone depends on an Apple decision (F15). No source says that an anchor alarm qualifies. |
| Comparison row "Alert on a sleeping phone, no internet [VERIFY]": A "No", B "No", C "Possible", E "Possible, with the companion" | A, B: see Option A. C, E: "Possible" needs two Apple entitlements (F12, F13) on iOS, and user settings on Android (F24, F26, F29). | Replace the single word by a per-platform entry. |
| Comparison row "One update point (CORE-PL-01)" | Not affected. The companion has its own update path (an app store or a side-load). I did not research the iOS side-load route. | [VERIFY] the iOS distribution path for an app with the entitlements (F12). |
| Open question 1: "Must a phone in the cabin be an escalation device ...?" | A phone can be one only on the native path. A web app alone cannot promise it. | Input for OQ-CORE-7. It does not answer it. |

## Findings that stay open

1. No Apple source I read says whether an anchor alarm gets the Critical Alerts entitlement (F15). Only Apple can say. An app that does not get it still has Time Sensitive (F16), which the user can turn off.
2. A test is needed: a phone on a Wi-Fi router with no internet (L1). The test shows what Android and iOS do with the link (F28), and whether Local Push Connectivity and a foreground service keep the socket over a night.
3. The facts depend on the iOS and Android versions of the day. Record the version with each test result.

## Not covered

- Wearables, and a dedicated hardware alarm device (for example a siren on the boat network or on NMEA 2000). The Signal K guide names both (F33). They are outside the question.
- Prices. No price is given in this file.
