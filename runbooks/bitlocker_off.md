# Drive is not encrypted

Do this first when: the device has checked in recently. Missing encryption is a common reason for a device being noncompliant.

Why it matters: anyone who has the device can read the files on an unencrypted drive.

Steps:

1. Open the Intune encryption report and read the status details for the device.
2. Check that a BitLocker policy is assigned to the device.
3. Check that the TPM security chip is present and ready.

Source: https://learn.microsoft.com/intune/device-management/monitor-encryption