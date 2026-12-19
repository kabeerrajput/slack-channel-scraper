# Slack Channel Message Scraper

A Python and Selenium script that collects message and thread reply text from Slack channels you belong to, starting from 1 January 2025, and saves it as JSON.

## How it works

- Opens Slack in Chrome and waits for you to sign in yourself
- Jumps to the start date in each channel
- Scrolls through the history, opening reply threads
- Removes duplicate messages and writes the result to a JSON file

## Setup

Requires Python 3.10+ and Google Chrome.

1. `pip install -r requirements.txt`
2. Copy `communities.example.json` to `communities.json` and add your workspace URL and channel IDs.
3. Run `python SlackScrapper.py`, sign in to Slack, then press Enter in the terminal.

## Use responsibly

Only collect messages where the workspace owner allows it. Slack messages can contain personal information, so do not share the output.
