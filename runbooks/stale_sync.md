# Device has not checked in

Do this first when: always, if this issue is present. Old data can make every other issue look wrong.

Why it matters: Intune only knows what the device told it at the last check-in.

Steps:

1. Ask the user whether the device is switched on and connected to the internet.
2. In the Intune admin center, open the device and choose Sync.
3. Check whether the last check-in time changes. If it does not, check the enrollment on the device.

Source: https://learn.microsoft.com/intune/device-management/actions/sync