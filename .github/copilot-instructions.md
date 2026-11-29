# Copilot instructions

## Project direction

- This is a coding-education game centered on growing a village through block-based programming.
- The intended game view is top-down. The planned screen places the game view on the left and the block assembly area on the right.
- The player-controlled explorer and villagers have different roles: the player explores and rescues petrified villagers, while villagers carry out assigned work through blocks. Villager roles may have role-specific blocks.
- The village-survival, crafting, exploration, rescue, and expansion story is still a draft. Treat `story.md` as the editable source of story decisions, not as fixed canon; keep story changes consistent with the project's current direction.

## Repository conventions

- Write detailed commit messages in Korean.
- Record important commands in the repository's `AGENTS.md` or `CLAUDE.md`, as appropriate to the workflow in use.
- Follow the existing implementation and project documentation when resolving details not specified here; do not assume a framework, game engine, or architecture that the repository does not establish.

## Build, test, and lint

- No build, test, or lint commands could be verified from the project files available during this review. Check the repository's manifests and documentation before running or documenting commands; do not invent commands.
- Once test commands are identified, document the focused/single-test invocation alongside the full-suite command.

## Architecture

- The available project description defines the intended gameplay and screen layout, but does not describe the implemented code architecture. Inspect the relevant source and configuration before changing how the game view, block editor, or villager behavior are connected.
