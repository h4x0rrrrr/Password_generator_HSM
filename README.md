h4x0rrrrr
Password_generator_HSM
Repository navigation
Code
Issues
Pull requests
Actions
Projects
Wiki
Security and quality
Insights
Settings
Files
Go to file
t
T
README.md
password_gen.py
Password_generator_HSM
/
README.md
in
main

Edit

Preview
Indent mode

Spaces
Indent size

2
Line wrap mode

Soft wrap
Editing README.md file contents
1
2
3
4
5
6
7
8
9
10
11
12
13
14
15
16
17
18
19
20
21
22
23
24
25
26
27
28
29
30
31
32
33
34
35
36
37
38
39
40
41
42
43
44
45
46
47
48
49
50
51
52
53
54
55
56
57
58
59
60
61
gen_wordlist.py

A targeted password mutation / wordlist generator built for the Evasive lab (Hack Smarter Christmas). Instead of brute-forcing a full charset, it takes a known or guessed base password plus known usernames and applies the kind of realistic tweaks real users make — case changes, year swaps, light leetspeak, common suffixes — to produce a small, high-signal candidate list for password spraying / cracking against the lab targets.

Why this instead of crunch / full brute force

Crunch and raw charset brute force generate every combination in a search space, which gets huge fast and has no concept of "realistic human habits." This script instead encodes the actual patterns people use when they're told to "change your password" (swap the year, capitalize a letter, bolt on a ! or 123), so the list stays small (currently ~500 entries) but hits the patterns that actually show up in the wild — and in this lab.

Built for this lab, reusable everywhere

This copy is configured for the Evasive lab's known base password and the two usernames found during recon. To point it at a different box/engagement, you only need to touch three variables at the top of the script:

python
BASE_PASSWORD = "NewUser2024!"      # the known/guessed password for this target
NAMES         = ["alfonso", "roger"] # usernames discovered on this target
YEARS         = ["2023", "2024", "2025", "2026"]  # years worth trying (e.g. if the box year differs)

Everything else (case mutation, leet rules, suffixes) is generic and doesn't need to change between engagements.

Usage
bash
python3 gen_wordlist.py

Output is written to wordlist.txt by default, one candidate per line, sorted by length.

Override from the CLI without editing the file:

bash
python3 gen_wordlist.py -p "SomeOtherPass2025!" -u john mary -o other_target.txt
Flag	Meaning
-p / --password	Base password to mutate
-u / --usernames	One or more usernames to generate mutations for
-o / --output	Output wordlist file path
What it generates
Case variants: lower, UPPER, Capitalized, alternating (nEwUsEr)
Year swaps: detects a 4-digit year in the password and swaps in each configured year (full and 2-digit forms)
Light leetspeak: a→4, e→3, i→1, o→0, s→5 — one substitution at a time, plus the "swap everything" version, mirroring how people actually type leet rather than every mathematically possible variant
Common suffixes: !, 1, 123 appended to case variants
Username mutations: each username with years, suffixes, and a leet form (R0GER24, Alfonso!)
Username + password combos: alfonsoNewUser2024!, NewUser2024!roger, etc.
Example output (Evasive lab config)
roger
Roger!
R0GER24
alfonso
4lfonso1
alfonsoNewUser2024!
NewUser2024!roger
N3wUs3r2024!
NewUser2025!
Feeding it into a cracking/spraying tool
bash
# Hydra-style spray against SMB/WinRM with the generated list
hydra -L users.txt -P wordlist.txt <target> <protocol>

# Or offline cracking against a captured hash
hashcat -m <mode> hash.txt wordlist.txt
Notes
Keep YEARS tight (3–4 years) and leet subs capped at 1 — this is what keeps the list in the hundreds instead of exploding into the tens of thousands.
This tool is for use against systems/labs you're authorized to test (HSC, HTB, your own CTF boxes, authorized engagements) — not for anything else.

Use Control + Shift + m to toggle the tab key moving focus. Alternatively, use esc then tab to move to the next interactive element on the page.
No file chosen
Attach files by dragging & dropping, selecting or pasting them.
