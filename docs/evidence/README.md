# Evidence

## Reproduce the CI report

From the repository root, with Terraform and Python 3 installed, run:

```sh
terraform init -backend=false -input=false
make evidence
python3 -m json.tool control-evidence.json
```

The CI test job uses Terraform 1.9.8 and keeps the JSON as the **control-evidence** artifact for 30 days. No AWS credentials are needed. The report records the Git commit, working tree status, Terraform version, test files, completed run names and outcomes. It excludes plans and state.

Read a control's `tests` list, then find each name in `runs`. For example, CP-13 points to the test that checks both log buckets for public access protection and a TLS deny covering all actions, principals and bucket and object resources. CP-10 requires both the baseline logging run and the Object Lock run. A negative test passes when Terraform rejects the intended invalid configuration.

The [control matrix](../compliance-mapping.md) is the source of the test names. CI rejects missing or duplicate controls, references to missing runs, failed or skipped runs, or a missing or inconsistent summary. The 21 mapped rows report `mock_tests_passed` only after the whole suite succeeds. CP-08 and CP-19 require manual evidence. CP-24 and CP-25 depend on separate CI and scanner evidence. All four report `outside_terraform_tests`.

A passing run supports only the assertions in its test block. Obtain operating evidence separately using the commands in the matrix.

## Historical example

| File | What it shows |
| --- | --- |
| [terraform-test.txt](terraform-test.txt) | `terraform test` on 2026-12-28 with Terraform 1.17.3: 27 runs passed against a mocked AWS provider |

**Limits.** The tests check the planned configuration, not a live account. There is no evidence here from a real deployment, such as an alarm e-mail; [compliance-mapping.md](../compliance-mapping.md) lists the command an auditor would run for each control after `apply`.
