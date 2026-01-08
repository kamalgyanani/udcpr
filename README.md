# Flask App on DreamHost Shared Hosting (CGI)

This guide helps you deploy a simple Flask application to DreamHost shared hosting using CGI.

## Files

-   `app.py`: The Flask application.
-   `dispatch.cgi`: The script that Apache calls. It sets up the environment and runs the Flask app.
-   `requirements.txt`: List of Python dependencies.
-   `.htaccess`: Configures Apache to route traffic to `dispatch.cgi`.

## Deployment Instructions

### 1. Upload Files

Upload all the files (`app.py`, `dispatch.cgi`, `requirements.txt`, `.htaccess`) to your domain's root directory (e.g., `example.com/`) using FTP or SFTP.

### 2. Connect via SSH

Log in to your DreamHost account via SSH. If you haven't enabled SSH, you can do so in the DreamHost panel under **Users > Manage Users**.

### 3. Set Up Python Virtual Environment

Navigate to your domain directory:

```bash
cd example.com
```

Create a virtual environment named `venv`. You should use the Python version installed on the server. DreamHost usually has `python3` available.

```bash
python3 -m venv venv
```

### 4. Install Dependencies

Activate the virtual environment and install Flask:

```bash
source venv/bin/activate
pip install -r requirements.txt
```

### 5. Set Permissions

The `dispatch.cgi` file must be executable. Run the following command:

```bash
chmod 755 dispatch.cgi
```

### 6. Test

Open your website in a browser (e.g., `http://example.com`). You should see "Hello, World! Hosted on DreamHost via CGI.".

## Troubleshooting

-   **Internal Server Error (500)**:
    -   Check permissions: Ensure `dispatch.cgi` is 755 (rwxr-xr-x).
    -   Check line endings: If you edited files on Windows, ensure `dispatch.cgi` uses Unix line endings (`LF`), not Windows (`CRLF`). You can fix this with `dos2unix dispatch.cgi`.
    -   Check logs: Look at the `error.log` file in your domain's log directory (usually `~/logs/example.com/http/error.log`).
-   **"Error launching application"**:
    -   The script tries to print Python errors to the browser. Read the error message displayed to debug import issues.
