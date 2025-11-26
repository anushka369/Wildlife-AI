# Contributing to WildGuard AI

Thank you for your interest in contributing to WildGuard AI! This document provides guidelines for contributing to the project.

## Code of Conduct

By participating in this project, you agree to maintain a respectful and inclusive environment for all contributors.

## How to Contribute

### Reporting Issues

If you find a bug or have a suggestion:

1. Check if the issue already exists
2. Create a new issue with a clear title and description
3. Include steps to reproduce (for bugs)
4. Add relevant labels

### Submitting Changes

1. **Fork the Repository**
   ```bash
   git clone https://github.com/yourusername/wildguard-ai.git
   cd wildguard-ai
   ```

2. **Create a Branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Make Changes**
   - Write clear, commented code
   - Follow existing code style
   - Add tests if applicable
   - Update documentation

4. **Test Your Changes**
   ```bash
   # Run tests
   python -m pytest tests/
   
   # Test edge device code
   python3 edge-device/raspberry-pi/wildlife_detector.py
   
   # Test backend
   cd backend && npm test
   ```

5. **Commit Changes**
   ```bash
   git add .
   git commit -m "Add: Brief description of changes"
   ```

   Commit message format:
   - `Add:` for new features
   - `Fix:` for bug fixes
   - `Update:` for updates to existing features
   - `Docs:` for documentation changes
   - `Refactor:` for code refactoring

6. **Push and Create Pull Request**
   ```bash
   git push origin feature/your-feature-name
   ```
   
   Then create a pull request on GitHub with:
   - Clear description of changes
   - Reference to related issues
   - Screenshots/videos if applicable

## Development Setup

### Prerequisites

- Python 3.8+
- Node.js 16+
- Docker (optional)
- Raspberry Pi (for edge testing)

### Local Development

1. **Clone Repository**
   ```bash
   git clone https://github.com/yourusername/wildguard-ai.git
   cd wildguard-ai
   ```

2. **Setup Python Environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Setup Backend**
   ```bash
   cd backend
   npm install
   cp ../.env.example .env
   # Edit .env with your configuration
   npm run dev
   ```

4. **Setup Frontend**
   ```bash
   cd frontend
   npm install
   npm start
   ```

## Coding Standards

### Python

- Follow PEP 8 style guide
- Use type hints where applicable
- Write docstrings for functions and classes
- Maximum line length: 100 characters

Example:
```python
def process_audio(audio_data: np.ndarray, sample_rate: int = 16000) -> dict:
    """
    Process audio data and return detection results.
    
    Args:
        audio_data: Audio samples as numpy array
        sample_rate: Sample rate in Hz
        
    Returns:
        Dictionary containing detection results
    """
    # Implementation
    pass
```

### JavaScript/Node.js

- Use ES6+ features
- Follow Airbnb style guide
- Use async/await for asynchronous code
- Add JSDoc comments for functions

Example:
```javascript
/**
 * Store alert in database
 * @param {Object} alert - Alert object
 * @returns {Promise<number>} Alert ID
 */
async function storeAlert(alert) {
  // Implementation
}
```

### React

- Use functional components with hooks
- Follow React best practices
- Use meaningful component names
- Keep components small and focused

## Testing

### Python Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=.

# Run specific test file
pytest tests/test_audio.py
```

### JavaScript Tests

```bash
# Backend tests
cd backend
npm test

# Frontend tests
cd frontend
npm test
```

## Documentation

- Update README.md for major changes
- Add/update docstrings and comments
- Update relevant documentation in `docs/`
- Include examples for new features

## Areas for Contribution

### High Priority

- [ ] Additional wildlife species support
- [ ] Improved model accuracy
- [ ] Power optimization for solar deployment
- [ ] Mobile app for rangers
- [ ] Multi-device coordination

### Medium Priority

- [ ] Additional edge device support (ESP32, Jetson)
- [ ] Advanced analytics and reporting
- [ ] Email/SMS alert integration
- [ ] Data export features
- [ ] Automated testing

### Low Priority

- [ ] UI/UX improvements
- [ ] Additional language support
- [ ] Performance optimizations
- [ ] Code refactoring
- [ ] Documentation improvements

## Dataset Contributions

If you have wildlife audio or image data to contribute:

1. Ensure you have rights to share the data
2. Verify data quality
3. Provide proper labels
4. Include license information
5. Submit via pull request or contact maintainers

## Questions?

- Open an issue for questions
- Join discussions in GitHub Discussions
- Contact maintainers directly

## Recognition

Contributors will be recognized in:
- README.md contributors section
- Release notes
- Project documentation

Thank you for contributing to wildlife conservation through technology! 🐾
