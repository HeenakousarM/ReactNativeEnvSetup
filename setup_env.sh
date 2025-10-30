#!/bin/bash
# React Native Environment Setup Script
# This script sets up environment variables for React Native development

echo "🔧 Setting up React Native environment variables..."

# Detect OS
if [[ "$OSTYPE" == "darwin"* ]]; then
    OS="mac"
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    OS="linux"
elif [[ "$OSTYPE" == "msys" ]] || [[ "$OSTYPE" == "cygwin" ]]; then
    OS="windows"
else
    OS="unknown"
fi

echo "📱 Detected OS: $OS"

# Find Android SDK
ANDROID_HOME=""
if [[ "$OS" == "mac" ]]; then
    ANDROID_PATHS=(
        "$HOME/Library/Android/sdk"
        "/Users/heena/Library/Android/sdk"
        "/Users/heena/Android/Sdk"
        "$HOME/Android/Sdk"
        "/usr/local/android-sdk"
        "/opt/android-sdk"
    )
elif [[ "$OS" == "linux" ]]; then
    ANDROID_PATHS=(
        "$HOME/Android/Sdk"
        "/usr/local/android-sdk"
        "/opt/android-sdk"
    )
elif [[ "$OS" == "windows" ]]; then
    ANDROID_PATHS=(
        "$HOME/AppData/Local/Android/Sdk"
        "C:/Android/Sdk"
    )
fi

for path in "${ANDROID_PATHS[@]}"; do
    if [[ -d "$path" ]] && [[ -d "$path/platform-tools" ]]; then
        ANDROID_HOME="$path"
        echo "✅ Found Android SDK at: $ANDROID_HOME"
        break
    fi
done

# Find Java Home
JAVA_HOME=""
if [[ "$OS" == "mac" ]]; then
    # Try java_home command first
    if command -v /usr/libexec/java_home >/dev/null 2>&1; then
        JAVA_HOME=$(/usr/libexec/java_home 2>/dev/null)
        if [[ -n "$JAVA_HOME" ]] && [[ -d "$JAVA_HOME" ]]; then
            echo "✅ Found Java via java_home: $JAVA_HOME"
        else
            JAVA_HOME=""
        fi
    fi
    
    # Fallback paths
    if [[ -z "$JAVA_HOME" ]]; then
        JAVA_PATHS=(
            "/opt/homebrew/opt/openjdk@17/libexec/openjdk.jdk/Contents/Home"
            "/opt/homebrew/opt/openjdk@11/libexec/openjdk.jdk/Contents/Home"
            "/Library/Java/JavaVirtualMachines/openjdk-17.jdk/Contents/Home"
            "/Library/Java/Home"
        )
        
        for path in "${JAVA_PATHS[@]}"; do
            if [[ -d "$path" ]]; then
                JAVA_HOME="$path"
                echo "✅ Found Java at: $JAVA_HOME"
                break
            fi
        done
    fi
fi

# Set environment variables
if [[ -n "$ANDROID_HOME" ]]; then
    export ANDROID_HOME="$ANDROID_HOME"
    export PATH="$PATH:$ANDROID_HOME/platform-tools:$ANDROID_HOME/tools:$ANDROID_HOME/tools/bin"
    echo "✅ Set ANDROID_HOME=$ANDROID_HOME"
    echo "✅ Added Android tools to PATH"
else
    echo "❌ Android SDK not found. Please install Android Studio."
fi

if [[ -n "$JAVA_HOME" ]]; then
    export JAVA_HOME="$JAVA_HOME"
    export PATH="$PATH:$JAVA_HOME/bin"
    echo "✅ Set JAVA_HOME=$JAVA_HOME"
    echo "✅ Added Java to PATH"
else
    echo "❌ Java not found. Please install Java 11 or 17."
fi

# Check if variables are set
echo ""
echo "🔍 Environment Check:"
echo "ANDROID_HOME: ${ANDROID_HOME:-'Not set'}"
echo "JAVA_HOME: ${JAVA_HOME:-'Not set'}"
echo ""

# Install Android SDK components if needed
if [[ -n "$ANDROID_HOME" ]] && [[ -d "$ANDROID_HOME/cmdline-tools/latest/bin" ]]; then
    echo "🔧 Checking Android SDK components..."
    SDKMANAGER="$ANDROID_HOME/cmdline-tools/latest/bin/sdkmanager"
    
    if [[ -f "$SDKMANAGER" ]]; then
        echo "Installing essential Android SDK components..."
        
        # Accept licenses
        yes | "$SDKMANAGER" --licenses >/dev/null 2>&1
        
        # Install essential components
        "$SDKMANAGER" "platform-tools" "platforms;android-33" "build-tools;33.0.0" >/dev/null 2>&1
        
        echo "✅ Android SDK components installed"
    fi
fi

# Test React Native doctor
if command -v npx >/dev/null 2>&1; then
    echo "🏥 Running React Native doctor..."
    npx react-native doctor
else
    echo "❌ npx not found. Please install Node.js."
fi

echo ""
echo "✅ Environment setup complete!"
echo "💡 To make these changes permanent, add the export commands to your shell profile:"
echo "   ~/.bashrc, ~/.zshrc, or ~/.profile"
