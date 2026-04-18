---
type: community
cohesion: 0.43
members: 7
---

# Encryption Tests

**Cohesion:** 0.43 - moderately connected
**Members:** 7 nodes

## Members
- [[Fernet uses random IV — same plaintext produces different ciphertext.]] - rationale - tests\test_encryption.py
- [[make_settings_with_key()]] - code - tests\test_encryption.py
- [[test_decrypt_round_trips()]] - code - tests\test_encryption.py
- [[test_decrypt_wrong_key_raises()]] - code - tests\test_encryption.py
- [[test_encrypt_different_each_call()]] - code - tests\test_encryption.py
- [[test_encrypt_returns_string()]] - code - tests\test_encryption.py
- [[test_encryption.py]] - code - tests\test_encryption.py

## Live Query (requires Dataview plugin)

```dataview
TABLE source_file, type FROM #community/Encryption_Tests
SORT file.name ASC
```
