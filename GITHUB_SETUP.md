# GitHub Repository Setup Guide

This guide helps you upload the simplicial LLM verification project to GitHub.

## Step 1: Extract the Package

```bash
# Extract the archive
tar -xzf simplicial-llm-verification.tar.gz

# Or if you're working directly in /mnt/data:
cd /mnt/data
```

## Step 2: Create GitHub Repository

1. Go to https://github.com/new
2. Repository name: `simplicial-llm-verification`
3. Description: "Simplicial topology framework for detecting higher-order inconsistencies in multi-agent LLM systems"
4. Choose: Public (for paper reviewers to access)
5. **DO NOT** initialize with README, .gitignore, or license (we have them)
6. Click "Create repository"

## Step 3: Initialize Git and Push

```bash
# Navigate to project directory
cd /mnt/data  # or your extracted folder

# Initialize git repository
git init

# Add all files
git add .

# Create initial commit
git commit -m "Initial commit: Simplicial LLM Verification framework"

# Add remote (replace USERNAME with your GitHub username)
git remote add origin https://github.com/USERNAME/simplicial-llm-verification.git

# Push to GitHub
git branch -M main
git push -u origin main
```

## Step 4: Verify Upload

Visit your repository at: `https://github.com/USERNAME/simplicial-llm-verification`

Check that you see:
- ✓ README.md displayed on homepage
- ✓ All folders: simplicial_llm/, scripts/, docs/, examples/
- ✓ License file
- ✓ Requirements.txt

## Step 5: Test Installation from GitHub

To verify reviewers can use it:

```bash
# In a fresh directory
git clone https://github.com/USERNAME/simplicial-llm-verification.git
cd simplicial-llm-verification

# Install
pip install -e .

# Run demo (no API key needed)
python scripts/demo_week4_simple.py
```

## Step 6: Update Paper with Repository Link

In your paper's "Code Availability" section, add:

```
The complete implementation is available at:
https://github.com/USERNAME/simplicial-llm-verification

Installation instructions and usage examples are provided in the repository README.
```

## Step 7: Create Release (Optional but Recommended)

For a stable version that reviewers can cite:

1. Go to your GitHub repo
2. Click "Releases" → "Create a new release"
3. Tag: `v0.1.0`
4. Title: "Initial Release - Paper Submission Version"
5. Description:
   ```
   Implementation for paper submission to AAAI/IJCAI 2025.
   
   Features:
   - Core simplicial belief complex
   - Multi-provider LLM integration (OpenAI, Anthropic, Liara)
   - 61 synthetic benchmarks (100% pass rate)
   - Real LLM experiment framework
   - 13,576x performance optimization
   
   See README.md for installation and usage instructions.
   ```
6. Attach: `simplicial-llm-verification.tar.gz`
7. Click "Publish release"

## Step 8: Add Badges to README (Optional)

Add these at the top of README.md:

```markdown
[![GitHub release](https://img.shields.io/github/v/release/USERNAME/simplicial-llm-verification)](https://github.com/USERNAME/simplicial-llm-verification/releases)
[![GitHub stars](https://img.shields.io/github/stars/USERNAME/simplicial-llm-verification)](https://github.com/USERNAME/simplicial-llm-verification/stargazers)
```

## Troubleshooting

### Large files error
If you get "file too large" error:
```bash
git lfs install
git lfs track "*.json"
git add .gitattributes
git commit -m "Add LFS tracking"
```

### Authentication issues
Use a personal access token instead of password:
1. GitHub Settings → Developer settings → Personal access tokens
2. Generate new token with 'repo' scope
3. Use token as password when pushing

## For Paper Reviewers

Add this section to your repository README:

```markdown
## For Paper Reviewers

This repository contains the complete implementation referenced in our paper submission.

**Quick verification**:
```bash
# Clone and install
git clone https://github.com/USERNAME/simplicial-llm-verification.git
cd simplicial-llm-verification
pip install -e .

# Run demos (no API keys needed)
python scripts/demo_week4_simple.py
python scripts/run_week4_experiments.py --demo

# Run synthetic benchmarks
python scripts/run_benchmarks.py
```

**Key results from paper**:
- Section 4.1: Synthetic benchmarks → `python scripts/run_benchmarks.py`
- Section 4.2: Real LLM experiments → `results/week4/` (after running with API key)
- Figure 2: Performance analysis → `docs/WEEK2_PROGRESS.md`
```

---

**Your repository is now ready for paper submission! 🎉**

The URL to include in your paper is:
`https://github.com/USERNAME/simplicial-llm-verification`
