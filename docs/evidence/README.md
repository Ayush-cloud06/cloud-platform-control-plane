# Evidence

| File | What it shows |
| --- | --- |
| [terraform-test.txt](terraform-test.txt) | `terraform test` on 2026-12-28 with Terraform 1.17.3: 27 runs passed against a mocked AWS provider |

**Limits.** The tests check the planned configuration, not a live account. There is no evidence here from a real deployment, such as an alarm e-mail; [compliance-mapping.md](../compliance-mapping.md) lists the command an auditor would run for each control after `apply`.
