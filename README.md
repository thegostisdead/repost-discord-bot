# Repost Discord Bot

Are you frustrated when you share a video link from Twitter or Reddit on Discord, only to find that you have to click on it to watch it?

This bot will solve all your problems!

When you share a link in the `#meme` channel, the bot will download and compress (if needed) the video before sending it as a reply to your original message.

# Configure

See the [`.env.example`](./.env.example).

# Deploy

```bash
docker compose up -d --build
```

# Supported websites

- Twitter
- Reddit
- Instagram

Feel free to open a pull request to add more!
