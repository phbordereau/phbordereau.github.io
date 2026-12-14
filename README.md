# Personal website

Static site, no build step. Open `index.html`, or serve the folder:

    python3 -m http.server 8000

## Files

| file | page |
|---|---|
| `index.html` | home: panorama banner (random), `profile1.jpg`, About me |
| `publications.html` | papers |
| `research.html` | invited talks, seminar talks, recorded talks |
| `other.html` | climate, AI, climbing and running, guitar and cooking |
| `style.css` | all styles |
| `main.js` | random banner + mobile menu |
| `cv.pdf` | linked from the home page |
| `images/` | pictures; `profile2.jpg` and `sle-simulation.jpg` are included, see `images/README.txt` |

## To finish

- Copy the remaining pictures into `images/` with the names in `images/README.txt`
  (`panorama1–19.jpg`, `profile1.jpg`, `profile3.jpg`, `cle_original.jpeg`,
  `circle_domain.jpeg`).
- The "Conformal uniformization of CLE" entry has no link yet: wrap the `<h3>` text
  in `publications.html` in an `<a>` when the preprint is online.
