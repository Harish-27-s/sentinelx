# SentinelX – Windows System Hardening & Compliance Engine  
Automated OS Security Compliance • Real-Time Drift Detection • Rollback-Safe Remediation

---

## 📌 Overview  
**SentinelX** is a cross-platform security hardening engine built to automatically assess, remediate, and enforce system security baselines.  
This project implements the **Windows-only** version aligned with **Annexure-A** of the NTRO Problem Statement (SIH 2025).

The goal is simple:

> **Make Windows systems secure, compliant, and auditable with one click.**

---

## 🚀 Features

### 🔍 Compliance Scanner  
- Runs **115 Windows hardening checks** using PowerShell  
- Compares actual value vs expected secure value  
- Generates standardized JSON results  
- Categorizes checks: Authentication, Password, Audit, Firewall, Network, Services, Policies, etc.

### 🛠️ Auto-Remediation  
- Applies secure settings safely  
- Each check has a corresponding fix  
- All changes logged with timestamps

### 🕒 Real-Time Drift Detection  
- Monitors for policy tampering  
- Alerts when a setting diverges from the expected baseline  
- Can auto-revert if configured

### 🔄 Rollback Engine  
- Before applying any change, SentinelX stores:
  - Registry value  
  - Policies  
  - Service states  
- Enables **safe undo** for every check

### 🧠 Modular Architecture  
- Each check lives in its own file:
  - `WIN-001.ps1`
  - `WIN-002.ps1`
  - …  
  - `WIN-115.ps1`
- Fully plug-and-play

### 📊 Dashboard (Controller)
- Scan results viewer  
- Apply/rollback controls  
- Drift monitor  
- Report exporter (PDF)  
- Clean, simple UI

---

## 📁 Repository Structure

```text
sentinelx/
├── agent/
│   ├── python/               # Main agent logic
│   ├── windows/              # PowerShell checks + rollback json
│   └── logs/                 # Agent and drift logs
├── controller/               # Dashboard + API
├── docs/                     # Architecture + Evidence
└── .github/                  # CI workflows
