# Notes

Spot for the skipper to keep notes, agents can ignore this file.

# Cameras

Lets talk about cameras. I would like cameras on board to support First Mate as well as the human crew.
For First Mate they will be useful for anchor watch, hazard detection, sail trim advice.
For the crew they will be useful for docking/anchoring assistance, security, and boat monitoring.
The big question the eternal struggle between buy vs build.
High quality image stabilization PTZ cameras are expensive. Can we get away with high resolution wide angle cheap cameras and then do image stabilization and PTZ stuff in software? What would the achetecture and hardware for that look like? How much effort would it be to build?
I am envisioning a camera cluster on the end of the spreaders, starboard and port, and a cluster under the boat above the water between the hulls. Maybe a cluster on the top of the mast as well.
Have a virtual top/down view of the outside of the boat for docking/anchoring as well as the ability to pan and zoom from any of the clusters to get a direct view of what is needed.
Same question for security. Should I just buy security cameras to put in the cockpit with onboard recording and be done with it. Or, if we are already doing a bunch of camera work in First Mate, will it be more effective to add basic security monitoring functionality there? All I really want is motion detection and recording as well as remote access.

# Different model effectiveness

# Automated AI query

# Librarian persona

The original idea for the Librarian was a persona to ingest and organize knowledge from sailing books.
It was also to be used to ingest and organize knowledge and best practices for AI development.
These knowledge stores would then power a sailing expeert AI that would help guide the development process.
I also have a long running Claude project I have used to help make decisions on the comissioning and fit out of the boat. This project has a lot of knowledge about the reasons behind decisions we made as well as my priorities and goals for the overall sailing life project.
I will continue to consult AI to make decisions about the boat maintinance and equipment, our sail schedule, etc.
I also want data collected by First Mate about the boat to inform these AI conversations when it would be helpful. As well as general sailing knowledge to help invorm these decisions.

So how do create and use this knowledge, and is it even really useful to bother?

First part: First Mate development.
Would it be helpful to have a sailing knowledge base to build a better AI sailing expert? Or are the models already trained on all of the interesting books and knowledge bases about sailing and ingesting and organizing these books would be duplicated effort.

Same question about AI software development best practices.

Second part: Continued sailing life project AI conversations.
How best do we manage the knowledge about the boat, how it was built, why decisions were made, and my preferences and goal. How do we merge that with information from First Mate about the current state of the boat, potential other sailing knowledge base

# Boat specific repo

How best to organize a boat specific repo and give access to agents. The repo will hold all the data about Nala that we have collected.

# Boat tracking app for family

Does Predictwind do everything I need

# Other

Add sea.ai as marketplace research for their vision tracking systems

Add Predictwind integration and tag source data for AIS data, etc.

Research Signal K Should first mate integrate with it or reproduce its functionality. Review the architecture. Should First Mate be a series of Signal K like plugins instead of a monolithic app? Or even just a UI and AI wrapper around existing and self built Signal K plugins?