# Cyber Workflow Regression Report

## Run Details

| Setting | Value |
|---|---|
| Run started | `2026-12-10T00:29:41+05:30` |
| Total tests | 10 |
| Report format | Markdown (`.md`) |


## TC01 - PASSED

| Setting | Value |
|---|---|
| Duration | 41.97 seconds |
| Query | How do I disable SMBv1 according to the CIS benchmark? |
| Expected route | use_rag=True, use_cve=False |
| Expected workflow | Planner -> Retrieval -> Validation -> Report |

### Planner Data Returned

```text
use_rag:
True
use_cve:
False
```

### Final Response

````text
According to the CIS Microsoft Windows 11 Enterprise Benchmark, to disable SMBv1 you should:

1. **Using PowerShell (recommended):**  
   - Open PowerShell as Administrator.  
   - Run the command:  
     ```powershell
     Disable-WindowsOptionalFeature -Online -FeatureName SMB1Protocol -NoRestart
     ```  
   - Restart the computer to apply the change.

2. **Using Windows Features GUI:**  
   - Press Win+R, type `optionalfeatures.exe`, and press Enter.  
   - In the Windows Features dialog, locate **SMB 1.0/CIFS File Sharing Support**.  
   - Uncheck it and all its sub-options.  
   - Click OK and restart the computer.

3. **Using Group Policy (for domain-joined machines):**  
   - Open Group Policy Management Console (`gpmc.msc`).  
   - Edit or create a GPO targeting the relevant computers.  
   - Navigate to:  
     `Computer Configuration → Administrative Templates → Network → Lanman Server`  
   - Set **Enable SMB1 protocol** to **Disabled**.  
   - Force a policy update (`gpupdate /force`) or wait for the next refresh, then restart.

4. **Using Registry Editor (for scripting or machines without PowerShell/GP):**  
   - Open Registry Editor (`regedit.exe`) as Administrator.  
   - Navigate to:  
     ```
     HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Services\LanmanServer\Parameters
     ```  
   - Create or modify a DWORD (32-bit) value named `SMB1` and set it to `0`.  
   - Then navigate to:  
     ```
     HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Services\LanmanWorkstation\Parameters
     ```  
   - Create or modify the DWORD `SMB1` and set it to `0`.  
   - Close the editor and restart the computer.

**Verification:**  
After reboot, run in PowerShell:  
```powershell
Get-WindowsOptionalFeature -Online -FeatureName SMB1Protocol
```  
The output should show `State : Disabled`.

---

Disabling SMBv1 is a Level 1 (high-impact) recommendation in the CIS benchmark because SMBv1 is obsolete, lacks modern security features, and is a common attack vector exploited by ransomware and worms. Disabling it reduces the attack surface and improves compliance with security best practices.
````

## TC02 - PASSED

| Setting | Value |
|---|---|
| Duration | 34.56 seconds |
| Query | What does CIS recommend for Windows password policies? |
| Expected route | use_rag=True, use_cve=False |
| Expected workflow | Planner -> Retrieval -> Validation -> Report |

### Planner Data Returned

```text
use_rag:
True
use_cve:
False
```

### Final Response

```text
CIS recommends the following Windows password policies (based on the CIS Microsoft Windows 11 Enterprise Benchmark v5.0.1):

- **Enforce password history:** Remember at least 24 previous passwords to prevent reuse.
- **Maximum password age:** Set to 365 days or less (but not zero) to force regular password changes.
- **Minimum password age:** At least 1 day to prevent users from quickly changing passwords to bypass history.
- **Minimum password length:** At least 14 characters for strong passwords.
- **Password complexity:** Enabled, requiring a mix of uppercase, lowercase, digits, and symbols.
- **Relax minimum password length limits:** Enabled, so the 14-character minimum applies even to built-in accounts.
- **Store passwords using reversible encryption:** Disabled, to avoid storing passwords in plain text.

Additionally, related account lockout settings recommended by CIS include:

- **Account lockout duration:** At least 15 minutes.
- **Account lockout threshold:** 5 invalid attempts or fewer.
- **Reset account lockout counter after:** At least 15 minutes.
- **Allow Administrator account lockout:** Enabled.

These settings help protect against brute-force and credential-spraying attacks and align with CIS best practices for Windows security.
```

## TC03 - PASSED

| Setting | Value |
|---|---|
| Duration | 32.29 seconds |
| Query | Show the latest vulnerabilities affecting Windows SMB. |
| Expected route | use_rag=False, use_cve=True |
| Expected workflow | Planner -> Threat -> Validation -> Report |

### Planner Data Returned

```text
use_rag:
False
use_cve:
True
```

### Final Response

```text
The attempt to retrieve the latest vulnerabilities affecting Windows SMB encountered technical issues, so I couldn't provide specific recent CVEs at this time.

If you would like, I can share general information about common Windows SMB vulnerabilities and recommend reliable sources and methods to stay updated on new vulnerabilities as they are disclosed. Would you like me to do that?
```

## TC04 - PASSED

| Setting | Value |
|---|---|
| Duration | 11.98 seconds |
| Query | List the latest critical CVEs for OpenSSL. |
| Expected route | use_rag=False, use_cve=True |
| Expected workflow | Planner -> Threat -> Validation -> Report |

### Planner Data Returned

```text
use_rag:
False
use_cve:
True
```

### Final Response

```text
The attempt to retrieve the latest critical CVEs for OpenSSL encountered technical issues, so I couldn't provide the most recent specific CVE details at this time.

For up-to-date information on critical OpenSSL vulnerabilities, I recommend checking trusted sources such as:
- The National Vulnerability Database (NVD) at https://nvd.nist.gov
- The OpenSSL Security Advisory page at https://www.openssl.org/news/vulnerabilities.html
- Security mailing lists and advisories from major vendors

If you want, I can guide you on how to monitor these sources effectively or provide general advice on OpenSSL security. Let me know how you'd like to proceed!
```

## TC05 - PASSED

| Setting | Value |
|---|---|
| Duration | 37.25 seconds |
| Query | How can I secure Windows SMB against recent attacks? |
| Expected route | use_rag=True, use_cve=True |
| Expected workflow | Planner -> Retrieval + Threat (Parallel) -> Validation -> Report |

### Planner Data Returned

```text
use_rag:
True
use_cve:
False
```

### Final Response

```text
To secure Windows SMB against recent attacks, follow these best practices:

1. **Apply Latest Updates:** Ensure your Windows systems have all the latest security patches and updates installed to fix known SMB vulnerabilities.

2. **Disable SMBv1:** SMB version 1 is outdated and vulnerable. Disable SMBv1 and use SMBv2 or SMBv3, which have improved security features.

3. **Configure Firewalls:** Restrict SMB traffic through firewall rules to only trusted networks and hosts to minimize exposure.

4. **Enable SMB Signing:** Turn on SMB signing to protect against man-in-the-middle attacks by ensuring the integrity and authenticity of SMB communications.

5. **Use Strong Authentication and Access Controls:** Implement strong passwords and limit SMB share access to authorized users only.

6. **Monitor SMB Traffic and Logs:** Regularly review SMB-related logs and network traffic for any suspicious activity that could indicate an attack.

7. **Network Segmentation:** Isolate SMB servers from other parts of your network to contain potential breaches.

8. **Disable Unnecessary SMB Services:** Turn off SMB services that are not needed to reduce the attack surface.

Following these steps will significantly enhance your SMB security posture against recent threats. If you want, I can also provide specific CIS benchmark recommendations for securing Windows SMB.
```

## TC06 - PASSED

| Setting | Value |
|---|---|
| Duration | 43.52 seconds |
| Query | Recommend CIS controls for Apache HTTP Server and include recent CVEs. |
| Expected route | use_rag=True, use_cve=True |
| Expected workflow | Planner -> Retrieval + Threat (Parallel) -> Validation -> Report |

### Planner Data Returned

```text
use_rag:
True
use_cve:
True
```

### Final Response

```text
Here are recommended CIS Controls for securing Apache HTTP Server along with guidance on recent CVEs:

**Recommended CIS Controls for Apache HTTP Server:**

1. **Inventory and Control of Enterprise Assets**  
   Maintain an accurate inventory of all Apache HTTP Server instances and versions deployed.

2. **Secure Configuration for Hardware and Software**  
   - Apply CIS Benchmarks or secure configuration baselines for Apache HTTP Server.  
   - Disable unnecessary modules and services to reduce attack surface.  
   - Set strict file and directory permissions on configuration and web content files.

3. **Continuous Vulnerability Management**  
   Regularly scan Apache HTTP Server for vulnerabilities and apply patches promptly.

4. **Controlled Use of Administrative Privileges**  
   Limit administrative access to authorized personnel only; use least privilege principles.

5. **Maintenance, Monitoring, and Analysis of Audit Logs**  
   Enable detailed logging in Apache HTTP Server and monitor logs for suspicious activity.

6. **Email and Web Browser Protections**  
   Configure HTTPS with strong TLS settings; enforce security headers such as Content Security Policy (CSP), X-Frame-Options, X-Content-Type-Options, and HTTP Strict Transport Security (HSTS).

7. **Limitation and Control of Network Ports, Protocols, and Services**  
   Only enable necessary ports (e.g., 80, 443) and protocols; block unused services.

8. **Data Recovery Capabilities**  
   Regularly back up Apache HTTP Server configurations and web content.

9. **Implement Access Control and Authentication**  
   Use authentication mechanisms for sensitive areas and restrict access by IP or network where applicable.

10. **Conduct Regular Security Assessments**  
    Perform vulnerability assessments and penetration testing focused on Apache HTTP Server.

---

**Regarding Recent CVEs for Apache HTTP Server:**

I am currently unable to fetch the latest CVE details directly. However, you can check recent vulnerabilities from trusted sources such as:

- [Apache HTTP Server Security Reports](https://httpd.apache.org/security_report.html)  
- [National Vulnerability Database (NVD)](https://nvd.nist.gov/) — search for "Apache HTTP Server" or "httpd"  
- [CVE Details](https://www.cvedetails.com/) — filter by product "Apache HTTP Server"

These sources provide up-to-date information on vulnerabilities, including severity, affected versions, and mitigation advice.

---

If you want, I can assist later with specific recent CVEs once the data retrieval issue is resolved. Let me know if you would like that!
```

## TC07 - PASSED

| Setting | Value |
|---|---|
| Duration | 44.42 seconds |
| Query | How should I harden OpenSSH based on CIS recommendations and current vulnerabilities? |
| Expected route | use_rag=True, use_cve=True |
| Expected workflow | Planner -> Retrieval + Threat (Parallel) -> Validation -> Report |

### Planner Data Returned

```text
use_rag:
True
use_cve:
True
```

### Final Response

````text
To harden OpenSSH based on CIS (Center for Internet Security) recommendations and considering current vulnerabilities, follow these best practices:

1. **Disable Root Login**  
   - Set `PermitRootLogin no` in `/etc/ssh/sshd_config` to prevent direct root access via SSH.

2. **Use SSH Protocol 2 Only**  
   - Ensure `Protocol 2` is set, as protocol 1 is insecure and deprecated.

3. **Restrict User Access**  
   - Use `AllowUsers` or `AllowGroups` directives to limit SSH access to specific users or groups.

4. **Enforce Strong Authentication**  
   - Disable password authentication by setting `PasswordAuthentication no`.  
   - Use key-based authentication (public/private keys).  
   - Consider enabling two-factor authentication (2FA) for additional security.

5. **Configure Idle Session Timeout**  
   - Set `ClientAliveInterval` (e.g., 300 seconds) and `ClientAliveCountMax` (e.g., 0 or 3) to disconnect idle sessions automatically.

6. **Limit Authentication Attempts**  
   - Set `MaxAuthTries` to a low number (e.g., 3) to reduce brute-force attack risk.

7. **Use Strong Cryptographic Algorithms**  
   - Specify strong ciphers, MACs, and key exchange algorithms in `sshd_config`. For example:  
     ```
     Ciphers aes256-ctr,aes192-ctr,aes128-ctr
     MACs hmac-sha2-512,hmac-sha2-256
     KexAlgorithms curve25519-sha256@libssh.org,diffie-hellman-group-exchange-sha256
     ```
   - Disable weak or deprecated algorithms.

8. **Keep OpenSSH Updated**  
   - Regularly update OpenSSH to the latest stable version to patch known vulnerabilities.

9. **Enable and Monitor Logging**  
   - Ensure SSH logging is enabled (`LogLevel VERBOSE` or `INFO`) and regularly review logs for suspicious activity.

10. **Restrict SSH Access by Network**  
    - Use firewall rules (e.g., iptables, firewalld) or TCP wrappers to allow SSH connections only from trusted IP addresses or networks.

11. **Additional Measures**  
    - Disable X11 forwarding if not needed (`X11Forwarding no`).  
    - Disable SSH tunneling if not required (`AllowTcpForwarding no`).  
    - Use `Banner` to display legal notices before login.

---

**Regarding current vulnerabilities:**  
- Always monitor security advisories for OpenSSH and apply patches promptly.  
- Recent vulnerabilities often involve issues like privilege escalation, information disclosure, or authentication bypass, which are mitigated by keeping software updated and following the above hardening steps.

If you want, I can provide details on specific recent OpenSSH vulnerabilities to consider in your security posture. Would you like that?
````

## TC08 - PASSED

| Setting | Value |
|---|---|
| Duration | 47.34 seconds |
| Query | Explain how to secure Remote Desktop Protocol (RDP) and identify any known vulnerabilities. |
| Expected route | use_rag=True, use_cve=True |
| Expected workflow | Planner -> Retrieval + Threat (Parallel) -> Validation -> Report |

### Planner Data Returned

```text
use_rag:
True
use_cve:
True
```

### Final Response

```text
To secure Remote Desktop Protocol (RDP), implement the following best practices:

1. **Use Network Level Authentication (NLA):** Requires users to authenticate before a remote session is established, reducing unauthorized access risk.

2. **Enforce strong passwords and account lockout policies:** Use complex passwords and lock accounts after multiple failed login attempts to prevent brute force attacks.

3. **Restrict RDP access to specific users:** Limit login permissions to only those who need remote access.

4. **Use firewalls to restrict access:** Configure firewalls to allow RDP connections only from trusted IP addresses or networks.

5. **Change the default RDP port (3389):** Altering the port can reduce exposure to automated scanning and attacks.

6. **Use VPN or secure tunnels:** Access RDP through a Virtual Private Network or other encrypted tunnels to add an extra security layer.

7. **Enable encryption:** Ensure RDP sessions use strong encryption to protect data in transit.

8. **Keep systems updated:** Regularly apply security patches and updates to both RDP servers and clients.

9. **Monitor and log RDP activity:** Track login attempts and session activity to detect suspicious behavior.

10. **Implement multi-factor authentication (MFA):** Adding MFA significantly enhances security by requiring additional verification.

---

**Known Vulnerabilities in RDP:**

- **Remote Code Execution (RCE):** Some vulnerabilities allow attackers to execute arbitrary code remotely, potentially taking control of the system.

- **Man-in-the-Middle (MitM) Attacks:** Weak or absent encryption can enable attackers to intercept and manipulate RDP sessions.

- **Credential Theft:** Exploits targeting RDP can capture user credentials, especially if MFA is not enforced.

- **Brute Force Attacks:** Weak passwords and lack of account lockout policies make RDP susceptible to password guessing attacks.

- **Unpatched Vulnerabilities:** Attackers often exploit known vulnerabilities in outdated RDP implementations.

Because specific CVE data retrieval was unsuccessful, it is recommended to regularly consult trusted security databases such as the [National Vulnerability Database (NVD)](https://nvd.nist.gov/) or vendor advisories for the latest RDP vulnerabilities and patches.

---

If you want, I can provide detailed CIS benchmark recommendations or guidance tailored to specific operating systems like Windows 11. Would you like that?
```

## TC09 - PASSED

| Setting | Value |
|---|---|
| Duration | 39.92 seconds |
| Query | What CIS recommendations exist for Windows Firewall, and are there any recent Windows Firewall-related CVEs? |
| Expected route | use_rag=True, use_cve=True |
| Expected workflow | Planner -> Retrieval + Threat (Parallel) -> Validation -> Report |

### Planner Data Returned

```text
use_rag:
True
use_cve:
True
```

### Final Response

```text
Here is a summary based on the available information:

**CIS Recommendations for Windows Firewall:**
- Ensure Windows Firewall is enabled on all network profiles: Domain, Private, and Public.
- Configure inbound and outbound rules to restrict traffic strictly to what is necessary.
- Block all inbound connections by default except those explicitly required.
- Enable logging for dropped packets and successful connections to support auditing.
- Regularly review and update firewall rules to minimize the attack surface.
- Use Group Policy to enforce consistent firewall settings across enterprise environments.
- Disable unused firewall rules and services.
- Continuously monitor firewall status and alerts.

These align with general best practices recommended by the Center for Internet Security (CIS) for securing Windows Firewall.

**Recent Windows Firewall-related CVEs:**
- Attempts to retrieve recent CVEs specifically related to Windows Firewall encountered errors and no up-to-date CVE data could be fetched.
- For the latest and detailed vulnerability information, it is recommended to consult official sources such as:
  - The [National Vulnerability Database (NVD)](https://nvd.nist.gov/)
  - The [Microsoft Security Update Guide](https://msrc.microsoft.com/update-guide)
  
If you want, I can try again later to fetch recent CVEs or help guide you on how to search these databases manually.

Would you like assistance with that?
```

## TC10 - PASSED

| Setting | Value |
|---|---|
| Duration | 55.55 seconds |
| Query | Prepare a security assessment for Microsoft Exchange Server including CIS guidance and the latest vulnerabilities. |
| Expected route | use_rag=True, use_cve=True |
| Expected workflow | Planner -> Retrieval + Threat (Parallel) -> Validation -> Report |

### Planner Data Returned

```text
use_rag:
True
use_cve:
True
```

### Final Response

```text
Here is a comprehensive security assessment for Microsoft Exchange Server, incorporating CIS best practices and an overview of recent notable vulnerabilities based on publicly known information:

---

## Security Assessment for Microsoft Exchange Server

### 1. CIS Guidance and Best Practices

While the official CIS Benchmark specifically for Microsoft Exchange Server may not be directly accessible here, the following best practices align with CIS principles and general security hardening recommendations:

- **Patch Management**
  - Keep Exchange Server fully updated with the latest security patches from Microsoft.
  - Subscribe to Microsoft Security Response Center (MSRC) advisories to stay informed about new vulnerabilities and patches.

- **Minimize Attack Surface**
  - Disable or uninstall unnecessary Exchange Server roles and features.
  - Remove or disable unused services and protocols.
  - Limit the number of servers running Exchange roles to reduce exposure.

- **Authentication and Access Control**
  - Enforce strong password policies.
  - Implement Multi-Factor Authentication (MFA) for all administrative and privileged accounts.
  - Restrict administrative privileges to the minimum necessary.
  - Regularly audit and review user permissions and group memberships.

- **Secure Communications**
  - Use TLS encryption for all email transport and client-server communications.
  - Disable legacy protocols such as SSL 3.0 and early TLS versions.

- **Logging and Monitoring**
  - Enable detailed auditing of administrative actions and mailbox access.
  - Monitor logs for suspicious activities and potential indicators of compromise.
  - Integrate Exchange logs with centralized Security Information and Event Management (SIEM) systems.

- **Network Security**
  - Place Exchange Servers behind firewalls.
  - Restrict inbound and outbound traffic to only required ports and IP addresses.
  - Use network segmentation to isolate Exchange Servers from other critical infrastructure.

- **Anti-Malware and Anti-Spam**
  - Deploy and maintain up-to-date anti-malware solutions integrated with Exchange.
  - Configure anti-spam filtering to reduce phishing and malicious emails.

- **Backup and Recovery**
  - Perform regular backups of Exchange databases and configurations.
  - Test restoration procedures periodically to ensure data integrity and availability.

- **Incident Response**
  - Develop and maintain an incident response plan specific to Exchange Server.
  - Train staff on recognizing and responding to Exchange-related security incidents.

---

### 2. Latest Notable Vulnerabilities in Microsoft Exchange Server

Microsoft Exchange Server has been the target of several critical vulnerabilities in recent years, some of which have been widely exploited in the wild:

- **ProxyLogon (CVE-2021-26855 and related CVEs)**
  - A set of vulnerabilities allowing unauthenticated remote code execution via server-side request forgery (SSRF) and privilege escalation.
  - Led to widespread attacks and data breaches.

- **ProxyShell (CVE-2021-34473, CVE-2021-34523, CVE-2021-31207)**
  - Chain of vulnerabilities enabling remote code execution through Outlook Web Access (OWA).
  - Exploited to deploy web shells and malware.

- **Other Recent CVEs**
  - Various privilege escalation, information disclosure, and denial-of-service vulnerabilities continue to be discovered.
  - Microsoft regularly releases security updates addressing these issues.

**Recommendations:**

- Apply all Microsoft Exchange security updates immediately upon release.
- Monitor Microsoft’s official security advisories and CVE databases such as the [National Vulnerability Database (NVD)](https://nvd.nist.gov/) or [MSRC](https://msrc.microsoft.com/).
- Conduct regular vulnerability assessments and penetration testing focused on Exchange Server.

---

### Summary

To secure Microsoft Exchange Server effectively:

- Follow CIS-aligned hardening guidelines focusing on patching, access control, and minimizing attack surface.
- Maintain vigilant monitoring and logging.
- Implement strong network and authentication controls.
- Stay current with Microsoft security updates and promptly remediate vulnerabilities.
- Prepare for incident response and recovery.

---

If you need, I can assist with more detailed CIS Benchmark excerpts or help monitor for new vulnerabilities as they are published. Would you like assistance with that?
```

## Summary

| Metric | Result |
|---|---:|
| Passed | 10 |
| Failed | 0 |
| Executed | 10 / 10 |
| Total duration | 388.8 seconds |
| Run finished | 2026-12-10T00:36:10+05:30 |
