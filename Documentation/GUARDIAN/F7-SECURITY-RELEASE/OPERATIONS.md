# Operational Guidance

GUARDIAN is not a turnkey production service. Until the integration register is closed, treat phase modules as opt-in security components and do not rely on them as the sole protection for production workloads.

For engineering validation:
1. Record exact EXILE-OS commit and toolchain.
2. Run the relevant phase audit and test runner.
3. Preserve raw CI logs and classify evidence type.
4. Review default boot behaviour and opt-in configuration.
5. Confirm denied operations fail before side effects.
6. Record unresolved integration gaps.

Do not enable an opt-in feature on a production boot path solely because host tests pass.
