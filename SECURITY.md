# Security and patient data

OpenPerio is a single HTML file that runs entirely in the browser. It makes no
network requests, has no server, no account system and no telemetry. That is the
security model, and it is deliberate.

## What the tool does not protect

- **The JSON file is not encrypted.** Anyone who obtains it can read everything in it.
- **Browser local storage is not a medical record system.** Anyone using the same
  device profile can read it, it does not travel between devices, and clearing
  browser data erases it.
- **The printed sheet and the exported CSV** are ordinary paper and text files.

For clinical use, keep a copy in a protected or encrypted folder or in your
practice management system, and delete the browser data after each patient.

## Reporting a problem

If you find a way in which the page sends data anywhere, or a defect that could
expose a patient record, please email **O.M.N.ALhajj@gmail.com** with the steps to
reproduce it and the browser version. Do not open a public issue for a privacy
defect, and never attach a real patient file.

Please do not include patient identifiers in any issue, pull request, screenshot
or test fixture. The demo cases that ship with the app are fictional and are the
right material to work with.
