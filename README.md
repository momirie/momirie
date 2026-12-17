<p>
  <a href="https://www.linkedin.com/in/mohamedmirie/"><img alt="LinkedIn: mohamedmirie" src="https://img.shields.io/badge/LinkedIn-mohamedmirie-161616?style=flat-square&logo=linkedin&logoColor=white"></a>
  <a href="mailto:mohamedmirie@gmail.com"><img alt="Email: mohamedmirie@gmail.com" src="https://img.shields.io/badge/Email-mohamedmirie%40gmail.com-161616?style=flat-square&logo=gmail&logoColor=white"></a>
</p>

<br>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/tracefix-logo-reversed.svg">
  <img alt="Tracefix" src="assets/tracefix-logo.svg" height="29">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/headline-dark.svg">
  <img alt="Your fix passed CI. Now let’s try to break it." src="assets/headline-light.svg" width="440">
</picture>

Tracefix takes a bug fix, written by a coding agent or a person, and produces a **Fix Receipt**: evidence from
real test runs that the bug existed, that the fix removes it and that the tests guard it. Then **Break My Fix**
runs generated inputs against the fixed code and reports one that still breaks it, or how many it tried.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/run-dark.svg">
  <img alt="A recorded Tracefix run on a partial fix: nine stages, then a COUNTEREXAMPLE: parse_port(raw='') raises ValueError, found among 420 generated inputs." src="assets/run-light.svg" width="100%">
</picture>

- Models write the tests and propose the attacks. Every pass or fail comes from code that ran, never from a
  model's opinion.
- Property-based testing with Hypothesis searches for an input that still breaks the fix, and mutation testing
  checks that the tests guard it.
- It runs as a command-line tool and as a GitHub Action that posts the receipt on the pull request.

<details>
<summary>Technical details</summary>
<br>

- **Sandbox.** Generated tests run in throwaway copies, sandboxed with bubblewrap on Linux, with
  whole-process-tree kills and tamper detection around every run.
- **Behaviour diff.** The same generated inputs run on the old and the fixed code; every change in behaviour is
  listed and labelled as intended or not.
- **Benchmark.** 200+ runs against real-world bug fixes, including patches written by AI coding agents. The
  release gates are still open, which is why it isn't public yet.
- **Codebase.** Python with `mypy --strict`, 3,100+ tests, CI on Linux and Windows.

</details>

In active development. Private until it passes its own release gates.

I work in Python, Java, TypeScript and JavaScript, with pytest, Hypothesis, Git, GitHub Actions, Docker and Linux.
