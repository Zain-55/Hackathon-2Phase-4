# Patch to fix bcrypt/passlib compatibility issue
try:
    import bcrypt

    # Create a proper __about__ object with the expected attributes
    if not hasattr(bcrypt, '__about__'):
        class AboutObj:
            __version__ = "4.2.0"

        bcrypt.__about__ = AboutObj()

    # Ensure the __version__ attribute exists as well
    if not hasattr(bcrypt, '__version__'):
        bcrypt.__version__ = "4.2.0"

except ImportError:
    pass