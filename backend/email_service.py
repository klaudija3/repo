"""Email service for sending verification and password reset emails"""
import logging
from datetime import datetime, timedelta
from flask import render_template_string
from flask_mail import Mail, Message
from flask_jwt_extended import create_access_token

logger = logging.getLogger(__name__)

mail = Mail()


def init_mail(app):
    """Initialize Flask-Mail with app"""
    mail.init_app(app)
    logger.info("Mail service initialized")


def generate_email_token(identity, config, token_type='email_verification'):
    """Generate a time-limited email token"""
    if token_type == 'email_verification':
        expires_delta = timedelta(seconds=config.EMAIL_VERIFICATION_EXPIRES)
    elif token_type == 'password_reset':
        expires_delta = timedelta(seconds=config.PASSWORD_RESET_EXPIRES)
    else:
        expires_delta = timedelta(hours=1)

    token = create_access_token(
        identity=identity,
        expires_delta=expires_delta,
        additional_claims={'token_type': token_type}
    )
    return token


def send_verification_email(email, username, token, config):
    """Send email verification message"""
    verification_url = f"{config.FRONTEND_URL}/auth/verify-email?token={token}"

    html_body = f"""
    <html>
        <body style="font-family: Arial, sans-serif;">
            <h2>Welcome to Bookstore!</h2>
            <p>Hi {username},</p>
            <p>Thank you for registering. Please verify your email address by clicking the link below:</p>
            <p><a href="{verification_url}" style="background-color: #4CAF50; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px;">Verify Email</a></p>
            <p>Or copy and paste this link in your browser:</p>
            <p>{verification_url}</p>
            <p>This link will expire in 24 hours.</p>
            <p>If you didn't create this account, please ignore this email.</p>
            <hr>
            <p style="color: #666; font-size: 12px;">© 2026 Bookstore. All rights reserved.</p>
        </body>
    </html>
    """

    msg = Message(
        subject='Verify Your Email - Bookstore',
        recipients=[email],
        html=html_body
    )

    try:
        mail.send(msg)
        logger.info(f"Verification email sent to {email}")
        return True
    except Exception as e:
        logger.error(f"Failed to send verification email to {email}: {str(e)}")
        return False


def send_password_reset_email(email, username, token, config):
    """Send password reset email"""
    reset_url = f"{config.FRONTEND_URL}/auth/reset-password?token={token}"

    html_body = f"""
    <html>
        <body style="font-family: Arial, sans-serif;">
            <h2>Password Reset Request</h2>
            <p>Hi {username},</p>
            <p>We received a request to reset your password. Click the link below to create a new password:</p>
            <p><a href="{reset_url}" style="background-color: #4CAF50; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px;">Reset Password</a></p>
            <p>Or copy and paste this link in your browser:</p>
            <p>{reset_url}</p>
            <p>This link will expire in 1 hour.</p>
            <p>If you didn't request a password reset, please ignore this email.</p>
            <hr>
            <p style="color: #666; font-size: 12px;">© 2026 Bookstore. All rights reserved.</p>
        </body>
    </html>
    """

    msg = Message(
        subject='Password Reset - Bookstore',
        recipients=[email],
        html=html_body
    )

    try:
        mail.send(msg)
        logger.info(f"Password reset email sent to {email}")
        return True
    except Exception as e:
        logger.error(f"Failed to send password reset email to {email}: {str(e)}")
        return False


def send_account_locked_email(email, username):
    """Send account locked notification"""
    html_body = f"""
    <html>
        <body style="font-family: Arial, sans-serif;">
            <h2>Account Security Alert</h2>
            <p>Hi {username},</p>
            <p>Your account has been locked due to multiple failed login attempts.</p>
            <p>Your account will be automatically unlocked in 15 minutes.</p>
            <p>If this wasn't you, please reset your password immediately.</p>
            <hr>
            <p style="color: #666; font-size: 12px;">© 2026 Bookstore. All rights reserved.</p>
        </body>
    </html>
    """

    msg = Message(
        subject='Account Security Alert - Bookstore',
        recipients=[email],
        html=html_body
    )

    try:
        mail.send(msg)
        logger.info(f"Account locked notification sent to {email}")
        return True
    except Exception as e:
        logger.error(f"Failed to send account locked email to {email}: {str(e)}")
        return False