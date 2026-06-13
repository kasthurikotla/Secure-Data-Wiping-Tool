# Secure Data Wiping Tool for Trustworthy IT Assets

## Overview

Secure Data Wiping Tool is a cybersecurity-focused application developed to support secure IT asset disposal, refurbishment, and reuse.

The system securely sanitizes sensitive data through secure overwriting techniques, verifies successful data destruction, and generates digitally signed certificates as proof of sanitization. This ensures that retired or reassigned IT assets no longer contain recoverable information while providing organizations with verifiable evidence of secure disposal.

The project includes both a Desktop Application and an Android Application, enabling secure data sanitization across multiple platforms.

---

## Problem Statement

Organizations frequently dispose of, recycle, refurbish, or reassign storage devices and IT assets that contain sensitive information.

Traditional deletion methods often leave recoverable traces of data, creating risks such as:

- Data breaches
- Unauthorized data recovery
- Privacy violations
- Regulatory non-compliance
- Loss of stakeholder trust

This project addresses these challenges through secure wiping, verification mechanisms, and digitally signed proof of destruction.

---

## Proposed Solution

The Secure Data Wiping Tool provides a complete data sanitization workflow:

1. Select a file or folder for sanitization.
2. Securely overwrite stored data.
3. Verify successful wiping.
4. Generate a digital certificate.
5. Digitally sign the certificate.
6. Store verifiable proof of successful sanitization.

This creates a transparent and auditable process for trustworthy IT asset management.

---

## Key Features

### Secure Data Sanitization

- Secure file wiping
- Secure folder wiping
- Multi-pass data overwriting
- Recovery-resistant data destruction
- Permanent removal of sensitive information

### Verification Module

- Post-wipe verification
- Integrity validation
- Wipe status confirmation
- Sanitization result tracking

### Digital Certificate Generation

- Automatic certificate creation
- Cryptographically signed certificates
- Tamper-resistant verification
- Proof of successful data destruction
- Compliance and auditing support

### Trust and Accountability

- Audit-friendly records
- Verifiable sanitization evidence
- Improved transparency
- Support for trustworthy IT asset disposal

### Cross-Platform Support

- Desktop Application
- Android Application
- Portable sanitization workflow

---

## Technical Stack

### Programming Language

- Python

### Desktop Framework

- Tkinter

### Mobile Framework

- Kivy

### Security Technologies

- Secure Overwrite Algorithms
- HMAC-Based Digital Signatures
- Certificate Validation
- SHA-256 Hashing
- Integrity Verification

### Libraries and Tools

- Cryptography
- Hashlib
- Logging
- OS Module
- Shutil
- Buildozer

---

## System Workflow

```text
User Selects File/Folder
            ↓
Secure Data Wiping
            ↓
Verification Process
            ↓
Integrity Validation
            ↓
Digital Certificate Generation
            ↓
Certificate Signing
            ↓
Audit Record Creation
```

---

## Project Structure

```text
SecureDataWipingTool/
│
├── Android/
│   ├── main.py
│   ├── buildozer.spec
│   └── Android application files
│
├── certs/
│   ├── Certificate generation
│   └── Digital signature modules
│
├── core/
│   ├── Secure wiping logic
│   └── Verification modules
│
├── gui/
│   ├── Desktop interface
│   └── User interaction components
│
├── verifiers/
│   └── Validation and integrity checks
│
├── vendor_tools/
│
├── run.py
├── requirements.txt
└── README.md
```

---

## Installation

### Clone Repository

```bash
git clone https://github.com/yourusername/SecureDataWipingTool.git
cd SecureDataWipingTool
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Running the Desktop Version

Launch the desktop application:

```bash
python run.py
```

### Desktop Features

- Secure file wiping
- Secure folder wiping
- Verification module
- Digital certificate generation
- User-friendly GUI

---

## Android Version

The project also includes an Android implementation built using Kivy.

### Android Technologies

- Kivy
- Python
- Buildozer
- Android SDK

### Building the APK

Install Buildozer:

```bash
pip install buildozer
```

Build the Android APK:

```bash
buildozer android debug
```

Generated APK:

```text
bin/*.apk
```

Install the APK on an Android device and launch the application.


### Android Features

- Mobile-friendly interface
- Secure wiping functionality
- Verification module
- Certificate generation
- Portable asset sanitization workflow


---

## Security Benefits

- Prevents unauthorized data recovery
- Protects sensitive organizational information
- Supports secure IT asset disposal
- Enhances transparency and accountability
- Provides verifiable proof of sanitization
- Strengthens stakeholder trust

---

## Feasibility and Viability

### Technical Feasibility

- Secure and achievable implementation
- Scalable architecture
- Cross-platform support
- Reliable verification mechanisms

### Financial Feasibility

- Low-cost deployment
- Open-source technologies
- Suitable for educational and organizational use

### Compliance and Governance

- Supports audit requirements
- Encourages responsible IT asset disposal
- Improves accountability and trust

---

## Potential Challenges

- Large-scale data wiping performance
- Regulatory compliance requirements
- System reliability
- Resource constraints

### Risk Mitigation Strategies

- System optimization
- Verification mechanisms
- Secure certificate generation
- Continuous testing and validation

---

## Future Enhancements

- NIST 800-88 compliant wiping
- DoD 5220.22-M support
- SSD Secure Erase support
- Cloud-based certificate storage
- Centralized asset tracking
- PDF audit reports
- Blockchain-backed audit logging
- Enterprise-scale deployment support

---

## Screenshots

### Desktop Application

```markdown
![Desktop interface](Screenshots/image.png)
```

### Wiping Process

```markdown
![Wiping](Screenshots/image1.png)
```

### Digital Certificate

```markdown
![Certificate](Screenshots/image-2.png)
```

---
## License

This project is licensed under the MIT License.

