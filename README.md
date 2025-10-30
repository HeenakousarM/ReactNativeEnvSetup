# React Native Environment Setup Multi-Agent System

A robust and dynamic multi-agent system built with CrewAI and Gemini 2.0 Flash for automated React Native environment setup across Windows, macOS, and Linux platforms.

## Problem Statement

Setting up a React Native development environment is a complex, error-prone process that requires:
- Installing multiple dependencies (Node.js, Java, Android SDK, Xcode)
- Configuring platform-specific settings
- Handling different operating systems (Windows, macOS, Linux)
- Managing two different development approaches (CLI vs Expo)
- Troubleshooting common setup issues

This multi-agent system automates the entire process, providing intelligent error handling, cross-platform compatibility, and dynamic configuration based on system capabilities.

## Tech Stack

### Programming Language
- **Python 3.8+** - Core implementation language

### Framework(s)
- **CrewAI** - Multi-agent orchestration framework
- **Rich** - Rich text and beautiful formatting in the terminal
- **Typer** - Modern CLI framework for Python
- **Pydantic** - Data validation using Python type annotations

### LLM
- **Gemini 2.0 Flash Experimental** - Google's latest large language model for agent reasoning and decision-making


#### ✅ Complete Android SDK Installation
- **Automatic Android SDK setup** - No more manual configuration required
- **Command line tools installation** - Installs `platform-tools`, `platforms`, and `build-tools`
- **Environment variable configuration** - Automatically sets `ANDROID_HOME` and `JAVA_HOME`
- **Multiple installation methods** - Homebrew, direct download, and fallback options

#### ✅ Improved Project Creation
- **Official React Native CLI commands** - Uses `npx @react-native-community/cli@latest init`
- **Official Expo commands** - Uses `npx create-expo-app@latest` as per React Native docs
- **Multiple fallback methods** - 4 methods for CLI, 4 methods for Expo
- **Timeout handling** - Optimized timeouts to prevent hanging
- **Skip install flags** - Uses `--skip-install` for faster project creation

#### ✅ Robust Error Handling
- **Pre-flight checks** - Clears npm cache, checks registry settings
- **Network optimization** - Handles slow connections and timeouts
- **Better diagnostics** - Detailed error messages and troubleshooting steps
- **Input validation** - Fixed input handling issues with carriage return characters

#### ✅ Environment Setup Automation
- **Automatic tool installation** - Installs Node.js, Java, Android SDK, Xcode tools
- **Path configuration** - Updates shell profile files for permanent setup
- **Project-specific setup** - Creates `.env` files in project directories
- **Cross-platform support** - Works on Windows, macOS, and Linux

### 🔧 Technical Improvements
- **Enhanced timeout handling** - 30s for React Native, 60s for Expo commands
- **Better command optimization** - Uses `--yes` flags and cache optimization
- **Improved logging** - More detailed progress tracking and error reporting
- **Cleaner code structure** - Removed manual project creation fallbacks

## Multi-Agent System Design

### The Crew (Agents)

#### 1. OS Detection Agent
- **Role**: Operating System Detection Specialist
- **Goal**: Detect and validate the operating system for React Native development
- **Backstory**: Expert in cross-platform development who can identify system requirements and compatibility issues
- **Responsibilities**: 
  - Detect current operating system and architecture
  - Validate OS compatibility with React Native
  - Provide platform-specific recommendations
  - Check system requirements and capabilities

#### 2. Environment Validation Agent
- **Role**: Environment Validation & Auto-Installation Specialist
- **Goal**: Validate and automatically install all required dependencies and development tools
- **Backstory**: Experienced DevOps engineer who ensures all development environments are properly configured and can automatically fix missing dependencies
- **Responsibilities**:
  - Check Node.js, npm, Java, Android SDK installations
  - **Auto-install missing tools** via Homebrew, winget, apt-get
  - **Configure Android SDK** with command line tools and essential components
  - **Set up environment variables** (ANDROID_HOME, JAVA_HOME, PATH)
  - **Export to shell profiles** for permanent configuration
  - Verify development tools (VS Code, Git, etc.)
  - Provide detailed installation diagnostics and troubleshooting

#### 3. React Native CLI Setup Agent
- **Role**: React Native CLI Setup Specialist
- **Goal**: Set up React Native CLI development environment using official commands
- **Backstory**: Senior React Native developer with expertise in CLI-based project setup and configuration
- **Responsibilities**:
  - Install React Native CLI globally
  - **Create projects using official commands** (`npx @react-native-community/cli@latest init`)
  - **Multiple fallback methods** for project creation
  - Configure Android and iOS platform settings
  - **Install project dependencies** with `npm install`
  - **Run environment diagnostics** with `npx react-native doctor`
  - Validate CLI setup

#### 4. Expo Setup Agent
- **Role**: Expo Setup Specialist
- **Goal**: Set up Expo development environment using official React Native documentation
- **Backstory**: Expo expert who specializes in rapid React Native development and cross-platform deployment
- **Responsibilities**:
  - Install Expo CLI
  - **Create projects using official commands** (`npx create-expo-app@latest`)
  - **Multiple fallback methods** with different templates
  - **Pre-flight checks** (npm cache, registry settings)
  - **Network optimization** for slow connections
  - Configure Expo settings
  - Validate Expo Go compatibility
  - Set up development workflow

### The Process (Tasks & Workflow)

The system follows a **sequential workflow** where agents collaborate in a specific order:

1. **OS Detection Phase**
   - OS Detection Agent analyzes the system
   - Validates operating system compatibility
   - Provides platform-specific information

2. **Environment Validation Phase**
   - Environment Validation Agent checks all dependencies
   - Validates development tools
   - Identifies missing requirements

3. **Setup Execution Phase** (Parallel paths based on user choice)
   - **React Native CLI Path**: RN CLI Setup Agent handles full native development setup
   - **Expo Path**: Expo Setup Agent handles managed workflow setup

4. **Final Validation Phase**
   - All agents collaborate to validate the complete setup
   - Error handling and recovery mechanisms activate if needed

### The Outcome

The system creates a **fully configured React Native development environment** that includes:
- Complete project structure with all necessary files
- Properly configured development tools and dependencies
- Platform-specific settings for Android and iOS development
- Validated environment ready for React Native development
- Comprehensive documentation and next steps

### Why a Multi-Agent System?

This project uses a Multi-Agent System (MAS) instead of a single monolithic AI call for several key reasons:

#### **Specialization**
Each agent is specialized for a specific aspect of the setup process:
- OS Detection Agent focuses solely on system analysis
- Environment Validation Agent specializes in dependency management
- Setup Agents are experts in their respective development approaches

#### **Modularity**
- **Independent Operation**: Each agent can function independently
- **Easy Maintenance**: Individual agents can be updated without affecting others
- **Extensibility**: New agents can be added for additional functionality
- **Reusability**: Agents can be reused in different contexts

#### **Fault Tolerance**
- **Error Isolation**: If one agent fails, others can continue
- **Recovery Mechanisms**: Specialized error handling for each agent type
- **Fallback Strategies**: Alternative approaches when primary methods fail
- **Graceful Degradation**: System continues with partial functionality

#### **Scalability**
- **Parallel Processing**: Multiple agents can work simultaneously
- **Resource Optimization**: Each agent uses only necessary resources
- **Load Distribution**: Workload is distributed across specialized agents

#### **Collaboration Benefits**
- **Knowledge Sharing**: Agents share context and results
- **Adaptive Behavior**: Agents adapt based on previous agent outputs
- **Quality Assurance**: Multiple agents validate each step
- **Comprehensive Coverage**: No aspect of setup is overlooked

## How to Run

### Requirements

#### System Prerequisites
- **Python 3.8+** - Core runtime environment
- **Node.js 18+** - Required for React Native development
- **Java 11+** - Required for Android development
- **Android Studio** - Required for Android development
- **Xcode** - Required for iOS development on macOS

#### API Requirements
- **Gemini API Key** - Get from [Google AI Studio](https://makersuite.google.com/app/apikey)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd MAS_ReactNative_ENV_Setup
   ```

2. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables**
   ```bash
   cp env_example.txt .env
   # Edit .env with your API keys
   ```

4. **Set up API keys**
   - Get Gemini API key from [Google AI Studio](https://makersuite.google.com/app/apikey)
   - Add to `.env` file:
     ```
     GEMINI_API_KEY=your_gemini_api_key_here
     ```

### Execution

#### Option 1: Interactive Setup (Recommended)
```bash
python main.py setup
```
This starts an interactive setup process with guided configuration.

#### Option 2: Quick Setup
```bash
python run_setup.py
```
This runs a quick setup with minimal interaction.

#### Option 3: Command Line Setup
```bash
# React Native CLI setup
python main.py setup --method cli --project MyApp

# Expo setup
python main.py setup --method expo --project MyExpoApp

# With specific OS
python main.py setup --os mac --method cli --project MyApp
```

#### Option 4: Environment Check
```bash
# Check current environment
python main.py check

# Run comprehensive diagnostics
python main.py doctor
```

#### Option 5: Demonstration
```bash
# Run system demonstration
python demo.py
```

## 🚀 Features

- **Multi-Agent Architecture**: Intelligent agents working together to handle different aspects of setup
- **Cross-Platform Support**: Windows, macOS, and Linux compatibility
- **Dual Setup Methods**: React Native CLI and Expo support
- **Intelligent Error Handling**: Advanced recovery mechanisms and troubleshooting
- **Interactive UI**: Rich command-line interface with real-time progress tracking
- **Comprehensive Validation**: Environment checks and dependency verification
- **Dynamic Configuration**: Adaptive setup based on system capabilities

## 📁 Project Structure

```
MAS_ReactNative_ENV_Setup/
├── agents/                    # Agent implementations
│   ├── base_agent.py         # Base agent class
│   ├── os_detection_agent.py # OS detection agent
│   ├── environment_validation_agent.py # Environment validation
│   ├── rn_cli_setup_agent.py # React Native CLI setup
│   └── expo_setup_agent.py  # Expo setup agent
├── ui/                       # User interface components
│   ├── interactive_setup.py # Interactive setup UI
│   └── dashboard.py         # Setup dashboard
├── tests/                    # Test suite
│   └── test_agents.py       # Agent tests
├── config.py                # Configuration settings
├── models.py                # Data models
├── crew_orchestrator.py     # CrewAI orchestration
├── error_handler.py         # Error handling
├── recovery_manager.py      # Recovery mechanisms
├── main.py                  # Main entry point
├── run_setup.py            # Quick setup script
├── demo.py                 # Demonstration script
├── requirements.txt        # Python dependencies
└── README.md               # This file
```

## 🔧 Configuration

### Environment Variables

```bash
# Required
GEMINI_API_KEY=your_gemini_api_key_here

# Optional
GEMINI_MODEL=gemini-2.0-flash-exp
TEMPERATURE=0.7
MAX_TOKENS=4096
```

### Command Line Options

```bash
python main.py setup [OPTIONS]

Options:
  --os TEXT              Operating system (windows/mac/linux)
  --method TEXT          Setup method (cli/expo)
  --project TEXT         Project name
  --dir TEXT             Target directory
  --auto-install         Auto-install missing dependencies
  --no-auto-install      Don't auto-install dependencies
  --verbose              Enable verbose output
  --help                 Show help message
```

## 🧪 Testing

Run the test suite:

```bash
python -m pytest tests/
```

Or run specific tests:

```bash
python tests/test_agents.py
```

## 🐛 Troubleshooting

### Common Issues

1. **API Key Not Set**
   - Ensure GEMINI_API_KEY is set in .env file
   - Verify the API key is valid

2. **Permission Denied**
   - Run with administrator/sudo privileges
   - Check file permissions

3. **Network Issues**
   - Check internet connection
   - Configure proxy settings if needed

4. **Dependency Missing**
   - Use auto-install option
   - Install dependencies manually

### Error Recovery

The system includes intelligent error recovery mechanisms:

- **Automatic Retry**: For transient errors
- **Fallback Strategies**: Alternative installation methods
- **Manual Recovery**: Step-by-step instructions
- **Recovery Suggestions**: Platform-specific solutions

## 📊 Monitoring

### Setup Progress

The system provides real-time progress tracking:

- Agent status monitoring
- Progress percentage
- Error tracking
- Recovery attempts

### Environment Status

Check your environment status:

```bash
python main.py check
```

## 🔄 Workflow

1. **OS Detection**: Identify and validate operating system
2. **Environment Validation**: Check all required dependencies
3. **Setup Execution**: Install and configure React Native/Expo
4. **Final Validation**: Verify complete setup
5. **Recovery**: Handle any errors that occur

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:

- Create an issue on GitHub
- Check the troubleshooting section
- Review the error recovery mechanisms

## 🚀 Future Enhancements

- [ ] GUI interface
- [ ] Docker support
- [ ] CI/CD integration
- [ ] Advanced project templates
- [ ] Plugin system
- [ ] Cloud deployment support

---

**Built with ❤️ using CrewAI and Gemini 2.0 Flash**