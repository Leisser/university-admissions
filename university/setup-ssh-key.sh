#!/bin/bash

# Script to help set up SSH key for GitHub Actions

echo "🔑 Setting up SSH key for GitHub Actions..."

# Check if SSH directory exists
if [ ! -d ~/.ssh ]; then
    mkdir -p ~/.ssh
    chmod 700 ~/.ssh
fi

# Generate SSH key
echo "Generating SSH key..."
ssh-keygen -t ed25519 -C "github-actions" -f ~/.ssh/github_actions_key -N ""

echo ""
echo "✅ SSH key generated successfully!"
echo ""
echo "📋 Next steps:"
echo ""
echo "1. Copy your PUBLIC key to the server:"
echo "   ssh-copy-id -i ~/.ssh/github_actions_key.pub username@your-server-ip"
echo ""
echo "2. Copy your PRIVATE key to GitHub Secrets:"
echo "   cat ~/.ssh/github_actions_key"
echo ""
echo "3. The private key content should be added to GitHub repository secrets as 'SSH_KEY'"
echo ""
echo "🔍 Your public key (for server):"
cat ~/.ssh/github_actions_key.pub
echo ""
echo "🔐 Your private key (for GitHub Secrets):"
echo "Copy everything between the lines below:"
echo "=========================================="
cat ~/.ssh/github_actions_key
echo "=========================================="
