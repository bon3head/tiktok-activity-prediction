# The parts designed not to be read

## In plain terms

Parts of the app are deliberately packaged so outsiders cannot easily
inspect them: code archives disguised as library files, custom
containers no standard tool opens, and models hidden under misleading
file extensions.

## The code

52 ZIP archives named like native libraries (`libdex_df_*.so`,
95.6 MB), 10 custom containers with a `KOM` header (29.3 MB,
unreadable), 11 document-scanning models wearing a ringtone file
extension (`.rtttl`), and one 2.62 MB blob at maximum entropy, which
means encrypted or compressed beyond recognition.

## What it means for you

Obfuscation is normal in commercial apps; it slows competitors and
cheaters. It also slows independent auditors, journalists, and
regulators trying to verify what an app does with your data. Notably,
the lie-down detector itself was not hidden: its field names are plain
text. The hidden layer is elsewhere, and its contents are unknown.
Unknown is not the same as sinister, but it is not auditable either.

## Proof

Census: `reports/secondary/lane3-obscured/REPORT-LANE3.md`,
raw data in `evidence/secondary/lane3-obscured/`.
