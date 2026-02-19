Project: Ganoderma-Setaria

This workspace contains a minimal Spring Boot server and a Python client prototype.

Server (minimal):
- Location: server/
- Run: cd server && mvn spring-boot:run

Client (prototype):
- Location: client/
- Install deps: python3 -m pip install -r client/requirements.txt
- Run: python3 client/client.py

Notes:
- For demo the client and server share a static AES key (base64) — replace with secure key management.
- Server uses AES-GCM and expects payloads with `nonce` and `ciphertext` fields.
# Ganoderma-Setaria
Ganoderma 紫芝,象征高效稳健; Setaria 猫尾草,象征鼠标移动轨迹. 这是一款桌面控制程序,可以操作鼠标键盘完成系列操作并实现某种动作宏.
