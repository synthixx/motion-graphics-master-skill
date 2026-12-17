# Security policy

## Supported versions

Security fixes are applied to the current default branch. Older snapshots may not receive updates.

## Reporting a vulnerability

Do not publish exploit details in a public issue. Use GitHub's private vulnerability reporting for this repository
when available. Include the affected path, impact, reproduction steps and a safe proof of concept.

## Safe use

- Review third-party skills and scripts before running them; an Agent Skill can execute local commands and access files
  through its host agent.
- Do not commit API keys, access tokens, private media, voice-model weights or personal data.
- Keep media and model caches outside the public repository unless redistribution rights are explicit.
- Treat downloaded footage, fonts, logos, audio and generated assets as separate licensing obligations.
- Use environment variables for provider credentials and redact them from logs and benchmark artifacts.
