# [PORT_SWIGGER] LAB 08: Reflected XSS with some SVG markup allowed

- **Target URL**: https://0af3006a04d37104805f03e4006100bc.h1-web-security-academy.net/
- **Level**: Practitioner
- **Vulnerability**: Reflected Cross-Site Scripting (XSS)
- **Defense Mechanism**: Web Application Firewall (WAF) blocking standard HTML tags, allowing some SVG markup.
- **Objective**: Bypass WAF and call alert() function.
- **Status**: [IN_PROGRESS]

---

## 1. Initial Reconnaissance
- Search functionality reflects user input into HTML body/context.
- Standard tags (<script>, <img>, <iframe>) are scrutinized by WAF rules.
- SVG markup subset is permitted by the backend filter.

## 2. Burp Intruder Fuzzing Plan
- **Phase 1 (Tags)**: Fuzz HTML/SVG tags to identify allowed elements:
  - Request: \GET /?search=<§§> HTTP/1.1  - Wordlist: PortSwigger XSS Cheat Sheet (Tags)
- **Phase 2 (Events)**: Fuzz events/attributes on identified allowed SVG tags:
  - Request: \GET /?search=<svg><allowed_tag%20§§=1> HTTP/1.1  - Wordlist: PortSwigger XSS Cheat Sheet (Events)
- **Phase 3 (Payload Assembling)**:
  - Construct SMIL animation payload: \<svg><allowed_tag on...=alert(1)>EOF
