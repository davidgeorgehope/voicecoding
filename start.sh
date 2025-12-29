#!/bin/bash
# Start Claude Voice Assistant + Claude Code session (no prompts)

cd /home/deck/voicecoding

# Ensure claude is in PATH (not always set from desktop entries)
export PATH="$HOME/.local/bin:$PATH"

# Start the voice assistant in background
source venv/bin/activate
python main.py &
VOICE_PID=$!

# Small delay to let it initialize
sleep 2

# Start Claude Code in home directory with no permission prompts
cd "$HOME"
claude --dangerously-skip-permissions

# Clean up voice assistant when claude exits
kill $VOICE_PID 2>/dev/null

# Keep terminal open if there was an error (remove this line once working)
read -p "Press Enter to close..."
