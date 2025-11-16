# 🏛 SentinelX – System Architecture
Version: 1.0.0  
Author: SentinelX Development Team  

SentinelX is a cross-platform automated hardening and compliance framework designed for Windows, Ubuntu, and CentOS.  
This document explains the architecture, internal components, data flow, and execution lifecycle of the system.

---

# 📘 Table of Contents
1. Overview  
2. Architecture Diagram  
3. Components  
   - Agent  
   - Windows Hardening Engine  
   - Check Runner  
   - Drift Detector  
   - Controller API  
   - Dashboard  
   - Evidence System  
   - Rollback Engine  
4. Execution Flows  
   - Scan Flow  
   - Apply Flow  
   - Drift Detection Flow  
   - Rollback Flow  
5. File & Directory Structure  
6. Technology Stack  
7. Security Considerations  
8. Extensibility  
9. Future Enhancements  

---

# 1. 🔎 Overview

SentinelX automates:

- System scanning  
- Benchmark compliance checking (Annexure-A, Annexure-B)  
- Hardening (PowerShell / Bash)  
- Rollback  
- Drift detection  
- Report generation  
- Evidence collection  

It follows an **Agent–Controller–Dashboard** model:

