# Portfolio maintenance

This repository publishes Jihun Chae's bilingual research portfolio and CV.

- Lead with Human-Centered AI and human-AI interaction. Show the current Ph.D.
  Student affiliation at KAIST. Play, accessibility and participatory research
  are substantive research domains, not the boundary of the research identity.
- `index.html` is the canonical bilingual career record. Keep stable record IDs.
  Generate the research overview with `tools/build_portfolio.py`, Korean with
  `tools/build_ko_page.py`, and web CVs with `tools/build_cv.py`, in that
  order. Do not independently edit generated copies.
- Verify new claims against original publications, official event information
  and the owner's evidence. Distinguish user-confirmed facts from independently
  checked facts in private review notes. Preserve official titles and author order.
- Distinguish conference papers, extended abstracts, journal articles, theses
  and presentations. Describe exploratory evidence without causal claims.
- Awards start with the recognition, then the event's purpose and organizer.
  Distinguish organizer, sponsor, funder and collaborator. Participation is an
  activity, not an award or a finalist selection. Never invent a reason for an award.
- Keep honors, awards and activities in reverse chronological order. Identify
  participation in each activity's metadata. Keep the Saudi ICDR hackathon visible
  among recent activities and include it in the research engineer resume.
- For hackathon entries, publish only approved award facts and public event
  context. Do not add undisclosed project ideas, implementation, architecture
  or internal judging details to public copy or commit metadata.
- Education keeps existing schools and degrees; only the current Ph.D. entry
  carries dates (2026–Present). Do not promote Student to Candidate.
- Use natural English and Korean. Avoid self-evaluative superlatives, repeated
  technology lists, invented metrics and middle-dot punctuation in new prose.
- Center the research introduction. Use white and neutral charcoal surfaces,
  with light mode as the default and existing theme preferences respected.
  Do not restore the Full CV / Research overview navigation controls. Detailed
  records remain accessible through section disclosures and existing CV URLs.
- Keep all six Methods and Tools categories permanently visible. Its heading
  is not a disclosure control. Preserve the bilingual methods and tool lists.
- Preserve complete career records in the Full CV. The research overview contains
  the identity diagram; selected publication and project previews were removed
  at the owner's request.
- Keep Bookshelf and Simulations disabled unless the owner asks otherwise.
  Disabled files are still public: synchronize their factual content too.
- Review desktop/mobile, both languages/themes, keyboard, reduced motion,
  no-JavaScript, old fragment URLs and browser print output.
  Automated accessibility checks are not a WCAG conformance certification.
- Run the repository checks documented in `tools/harness/README.md`. Bump asset
  versions and update CSP hashes and the stamp baseline when required.
- Keep evidence, screenshots, drafts, backups and local paths outside the
  repository. Only final web CV HTML belongs in `cv/`. Do not publish CV PDF files or
  download controls; the owner requested web-only CVs.
- Use a GitHub noreply commit identity. Never change repository visibility,
  rewrite published Git history, delete branches or change licensing without
  explicit authorization. Verify the actual Pages deployment before reporting
  a live update. Do not contact anyone or upload private research materials.
