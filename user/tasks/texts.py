EMAIL_CONFIRMATION_TEXT = """
Dear {email},

Thank you for registering with {company}! We're thrilled to welcome you to our community.

To complete your registration, please click on the following link to confirm your email address:

{confirmation_link}

If you didn't sign up for {company}, please disregard this email.


Welcome aboard!

Best regards,
{company} Team
"""

PASSWORD_RESET_CONFIRMATION_TEXT = """
Dear {email},

We received a request to reset the password associated with your {company} account. If you initiated this request, please follow the instructions below to reset your password.

To reset your password, click on the following link:

{confirmation_link}

If you didn't request a password reset or have changed your mind, you can ignore this email, and your password will remain unchanged.

For security reasons, this link will expire in {expiration_time} minutes. If the link has expired, please go to the Password Reset Page to initiate a new request.

Best regards,
{company} Team
"""

EMAIL_CHANGE_CONFIRMATION_TEXT = """
Dear {email},

We hope this message finds you well. This is a confirmation email regarding the recent change to the email address associated with your {company} account.

New Email Address: {new_email}

To change your email, click on the following link:

{confirmation_link}

If you did not initiate this change or if you have any concerns, please contact our support team.

For security reasons, this link will expire in {expiration_time} minutes. If the link has expired, please go to the Change Email Page to initiate a new request.

Thank you for using {company}.

Best regards,
{company} Team
"""
