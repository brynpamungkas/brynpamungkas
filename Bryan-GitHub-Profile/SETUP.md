# Setup — brynpamungkas GitHub profile

1. Create a public repository called `brynpamungkas` at https://github.com/new (or use the existing one, if present). The full repository name must be `brynpamungkas/brynpamungkas`.
2. Extract the ZIP. Upload `README.md`, the entire `assets/` directory, and `.github/workflows/profile-visuals.yml` to the repository root. `SETUP.md` is optional. Include the hidden `.github` directory; a Git client is the easiest way to preserve it. Do not upload the ZIP itself.
3. Commit to the default branch. If using the website, create `.github/workflows/profile-visuals.yml` via Add file → Create new file, pasting the workflow contents if the hidden folder was not uploaded.
4. Open Actions → Refresh profile visuals → Run workflow. If Actions is disabled, enable it. The workflow requests `contents: write`; repository or organization rules must permit the workflow to push to the default branch. No personal access token is needed for the intended public-data setup. Review the third-party actions before enabling; versions are major tags, not immutable commit SHAs.
5. Wait for the workflow to finish successfully; reload https://github.com/brynpamungkas. The initial placeholder SVGs will be replaced with real public activity data and animated snake graphics. The workflow is scheduled daily at 02:17 UTC (09:17 WIB); scheduled runs may be delayed or disabled after inactivity by GitHub.
6. Add semester projects by copying the example row in the HTML comment within Featured Work. Use real repository URLs, contributions and technologies. Update ongoing roles as necessary.

## Notes
- The header is a self-contained animated SVG; no external typing animation API is required. Its static appearance remains readable if animation is unavailable.
- The stats workflow uses public data available to its token. It does not claim complete private contribution coverage. If a step fails, the previous SVG files remain in the repository; inspect the workflow logs and rerun.
- Social badges and skill icons use Shields.io and Skill Icons, which require external services. Plain-text contact links and skill descriptions remain available.
- Confirm the year/official wording of your awards, the exact training titles and whether you want your email public before publishing. The Ganesha Karsa award year was left unspecified.
- Featured projects are public repositories visible on your GitHub profile; semester projects not provided were not invented. No robotics experience or robotics stack is promoted.

## References
- https://docs.github.com/en/account-and-profile/how-tos/profile-customization/managing-your-profile-readme
- https://github.com/stats-organization/github-readme-stats-action
- https://github.com/Platane/snk
- https://github.com/tandpfun/skill-icons
- https://shields.io/
