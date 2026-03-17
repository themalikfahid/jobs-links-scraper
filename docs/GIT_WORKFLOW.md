# Git Workflow Best Practices

This document outlines the Git branching strategy, commit conventions, and collaborative workflow for the Job_scraper project.

## 🌳 Branch Structure

```
main (production)
  ↑
  ├── develop (development)
  │     ↑
  │     ├── feature/selenium-enhancements
  │     ├── feature/add-linkedin-support
  │     ├── bugfix/fix-timeout-issue
  │     └── feature/improve-analysis
  │
  └── hotfix/critical-fix
```

### Branches Explained

1. **main** - Production-ready code
   - Protected branch (requires PR review)
   - All code must be tested and documented
   - Tag releases (v1.0.0, v1.0.1, etc.)

2. **develop** - Integration branch for features
   - Stable, but may have new features
   - Base for feature/bugfix branches
   - Regular merges to main for releases

3. **feature/\*** - New features
   - Branch from: `develop`
   - Merge back to: `develop` via PR
   - Naming: `feature/short-description`
   - Examples: `feature/add-lever-support`, `feature/improve-skill-extraction`

4. **bugfix/\*** - Bug fixes
   - Branch from: `develop`
   - Merge back to: `develop` via PR
   - Naming: `bugfix/description-of-fix`
   - Examples: `bugfix/fix-timeout-issue`, `bugfix/handle-missing-fields`

5. **hotfix/\*** - Critical production fixes
   - Branch from: `main`
   - Merge back to: `main` AND `develop`
   - Naming: `hotfix/description`
   - Examples: `hotfix/fix-csv-export-crash`

## 📋 Commit Message Convention

Follow the conventional commits specification:

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Types

- **feat**: A new feature
- **fix**: A bug fix
- **docs**: Documentation only changes
- **style**: Changes that don't affect code meaning (formatting, semicolons, etc.)
- **refactor**: Code change that neither fixes a bug nor adds a feature
- **perf**: Code change that improves performance
- **test**: Adding or updating tests
- **chore**: Build process, dependency updates, etc.

### Scope (Optional)

- selenium
- scrapy
- analysis
- docs
- ci
- deps

### Examples

```bash
# Feature
git commit -m "feat(scrapy): add skill extraction middleware"

# Bug fix
git commit -m "fix(selenium): handle timeout on slow connections"

# Documentation
git commit -m "docs(readme): add installation instructions"

# Refactoring
git commit -m "refactor(analysis): extract analyzer to separate module"

# With detailed explanation
git commit -m "feat(scrapy): add deduplication pipeline

- Prevents duplicate job entries by URL
- Reduces redundant storage
- Improves data quality

Closes #42"
```

## 🔄 Workflow Steps

### Creating a Feature Branch

```bash
# Update develop branch
git checkout develop
git pull origin develop

# Create feature branch from develop
git checkout -b feature/your-feature-name

# Make changes and commit
git add .
git commit -m "feat(scope): description"

# Keep branch updated
git fetch origin develop
git rebase origin/develop
```

### Creating a Pull Request

1. Push your branch to remote:
   ```bash
   git push origin feature/your-feature-name
   ```

2. Create PR on GitHub/GitLab with:
   - Clear title: `feat(scope): description`
   - Detailed description of changes
   - Link to related issues: `Closes #42`
   - List of breaking changes (if any)

3. PR template example:
   ```markdown
   ## Description
   Brief description of what this PR does.

   ## Related Issues
   Closes #42, #43

   ## Type of Change
   - [ ] Bug fix
   - [ ] New feature
   - [ ] Breaking change

   ## Testing
   - [ ] Tested locally
   - [ ] Added unit tests
   - [ ] Updated documentation

   ## Checklist
   - [ ] Code follows style guidelines
   - [ ] Self-reviewed changes
   - [ ] Comments added for complex logic
   - [ ] Documentation updated
   - [ ] No new warnings generated
   ```

### Code Review Checklist

Reviewers should check:

- ✅ Code follows project style and conventions
- ✅ Tests are included and passing
- ✅ Documentation is updated
- ✅ No hardcoded values or secrets
- ✅ Performance impact considered
- ✅ Error handling is appropriate
- ✅ No unnecessary dependencies added

### Merging Branches

```bash
# Update develop
git checkout develop
git pull origin develop

# Merge feature branch (via PR is preferred)
git merge --no-ff feature/your-feature-name

# Push to remote
git push origin develop

# Delete feature branch
git branch -d feature/your-feature-name
git push origin --delete feature/your-feature-name
```

## 🔖 Release Process

### Creating a Release

1. **Prepare release branch**:
   ```bash
   git checkout -b release/1.0.0 develop
   ```

2. **Update version numbers**:
   ```bash
   # Update __version__ in code
   # Update README.md
   # Update CHANGELOG.md
   ```

3. **Commit version bump**:
   ```bash
   git commit -m "chore(release): bump version to 1.0.0"
   ```

4. **Merge to main**:
   ```bash
   git checkout main
   git pull origin main
   git merge --no-ff release/1.0.0 -m "Merge branch 'release/1.0.0' into main"
   git tag -a v1.0.0 -m "Release version 1.0.0"
   git push origin main --tags
   ```

5. **Merge back to develop**:
   ```bash
   git checkout develop
   git merge --no-ff release/1.0.0
   git push origin develop
   ```

6. **Delete release branch**:
   ```bash
   git branch -d release/1.0.0
   git push origin --delete release/1.0.0
   ```

### Version Tagging

Use semantic versioning (MAJOR.MINOR.PATCH):

```bash
# Create annotated tag
git tag -a v1.0.0 -m "Release version 1.0.0: Initial production release"

# List tags
git tag -l

# Show tag details
git show v1.0.0

# Push tags to remote
git push origin --tags
```

## 📊 Example Workflows

### Feature Development

```bash
# 1. Start new feature
git checkout develop
git pull origin develop
git checkout -b feature/add-indeed-support

# 2. Make changes
# ... edit files ...
git add .
git commit -m "feat(selenium): add Indeed job board support"

# 3. Push and create PR
git push origin feature/add-indeed-support
# Create PR on GitHub

# 4. After review, merge
git checkout develop
git pull origin develop
git merge --no-ff feature/add-indeed-support
git push origin develop
git branch -d feature/add-indeed-support
```

### Bug Fix

```bash
# 1. Create bugfix branch from develop
git checkout develop
git pull origin develop
git checkout -b bugfix/fix-pagination-bug

# 2. Fix the bug
# ... edit files ...
git add .
git commit -m "fix(scrapy): handle pagination for large result sets"

# 3. Test locally
python -m pytest tests/

# 4. Push and create PR
git push origin bugfix/fix-pagination-bug
# Create PR with test evidence

# 5. Merge
git checkout develop
git merge --no-ff bugfix/fix-pagination-bug
git push origin develop
```

### Hotfix for Production

```bash
# 1. Create hotfix branch from main
git checkout main
git pull origin main
git checkout -b hotfix/fix-csv-crash

# 2. Fix critical issue
# ... edit files ...
git add .
git commit -m "fix(analysis): prevent crash on missing required_skills field"

# 3. Test thoroughly
python -m pytest tests/

# 4. Merge to main and develop
git checkout main
git merge --no-ff hotfix/fix-csv-crash
git tag -a v1.0.1 -m "Hotfix: CSV export crash"
git push origin main --tags

git checkout develop
git merge --no-ff hotfix/fix-csv-crash
git push origin develop

# 5. Clean up
git branch -d hotfix/fix-csv-crash
```

## 🚫 Rules and Restrictions

### Protected Branch Rules

**main branch**:
- Require pull request reviews before merging
- Require status checks to pass (tests, linting)
- Dismiss stale review approvals
- Require branches to be up to date before merging

**develop branch**:
- Require at least one approval
- Require passing CI/CD checks

### What NOT to do

❌ Commit directly to `main` or `develop`  
❌ Force push to public branches (`git push -f`)  
❌ Merge unreviewed code  
❌ Commit secrets or credentials  
❌ Add large binary files  
❌ Commit IDE-specific files (use .gitignore)  

## 📝 Changelog Management

Maintain a CHANGELOG.md:

```markdown
# Changelog

All notable changes to this project will be documented in this file.

## [1.0.0] - 2024-03-18

### Added
- Initial release with Selenium and Scrapy integration
- Job link extraction from Greenhouse and Lever boards
- Skill detection and extraction
- Job market analysis with visualizations

### Changed
- Improved error handling in spider pipelines
- Optimized database queries

### Fixed
- Fixed timeout issue in slow connections

### Security
- Updated dependencies for security patches
```

## 🔍 Code Quality Checks

Before pushing, run:

```bash
# Format code
black .
autopep8 --in-place --aggressive --aggressive *.py

# Lint
flake8 --max-line-length=100

# Type checking
mypy selenium/ scrapy_project/ analysis/

# Unit tests
pytest tests/ -v

# Coverage
pytest tests/ --cov=./ --cov-report=html
```

## 👥 Collaboration Guidelines

1. **Communicate** - Discuss major changes before coding
2. **Review thoroughly** - Take time to understand changes
3. **Be respectful** - Constructive feedback is valuable
4. **Document well** - Clear code is easy to review
5. **Keep branches short** - Merge frequently to avoid conflicts
6. **Rebase carefully** - Use `rebase` only on local branches

## 📞 Questions?

For questions about the workflow, refer to:
- [Git Documentation](https://git-scm.com/doc)
- [Conventional Commits](https://www.conventionalcommits.org/)
- [GitHub Flow Guide](https://guides.github.com/introduction/flow/)

---

**Last Updated**: March 18, 2024
