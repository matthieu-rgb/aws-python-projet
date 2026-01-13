import logging
import os

import boto3
from botocore.exceptions import ClientError
from flask import Flask, jsonify, redirect, render_template, request, url_for

app = Flask(__name__)

# Configuration
BUCKET_NAME = os.environ.get('S3_BUCKET_NAME', 'creativeflow-docs-matthieu')
AWS_REGION = os.environ.get('AWS_REGION', 'eu-west-3')

# Initialize S3 client (will use IAM role credentials)
s3_client = boto3.client('s3', region_name=AWS_REGION)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@app.route('/')
def index():
    """Main page showing upload interface and file list"""
    try:
        # List files in uploads folder
        files = list_uploaded_files()
        role_arn = get_current_role()
        return render_template('index.html', files=files, role=role_arn)
    except Exception as e:
        logger.error(f"Error loading index: {str(e)}")
        return render_template('index.html', files=[], error=str(e))

@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle file upload"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file selected'}), 400

    file = request.files['file']
    category = request.form.get('category', 'drafts')

    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    try:
        # Upload to appropriate folder based on category
        key = f"uploads/{category}/{file.filename}"
        s3_client.upload_fileobj(file, BUCKET_NAME, key)

        # Log the upload
        log_message = f"File uploaded: {key} by role: {get_current_role()}"
        logger.info(log_message)

        return jsonify({
            'message': 'File uploaded successfully',
            'file': file.filename,
            'category': category
        })
    except ClientError as e:
        error_msg = f"Upload failed: {str(e)}"
        logger.error(error_msg)
        return jsonify({'error': error_msg}), 500

@app.route('/download/<path:filename>')
def download_file(filename):
    """Generate presigned URL for file download"""
    try:
        # Generate presigned URL (valid for 1 hour)
        url = s3_client.generate_presigned_url(
            'get_object',
            Params={'Bucket': BUCKET_NAME, 'Key': f"uploads/{filename}"},
            ExpiresIn=3600
        )
        return redirect(url)
    except ClientError as e:
        logger.error(f"Download failed: {str(e)}")
        return jsonify({'error': 'Download failed'}), 500

@app.route('/files')
def list_files():
    """API endpoint to list files"""
    try:
        files = list_uploaded_files()
        return jsonify({'files': files})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/logs')
def view_logs():
    """View application logs (developers only)"""
    try:
        # Try to access app-logs folder
        response = s3_client.list_objects_v2(
            Bucket=BUCKET_NAME,
            Prefix='app-logs/'
        )

        logs = [obj['Key'] for obj in response.get('Contents', [])]
        return jsonify({'logs': logs, 'access': 'granted'})

    except ClientError as e:
        if 'AccessDenied' in str(e):
            return jsonify({
                'error': 'Access denied - Developer role required',
                'access': 'denied'
            }), 403
        return jsonify({'error': str(e)}), 500

def list_uploaded_files():
    """List all files in uploads folder"""
    try:
        response = s3_client.list_objects_v2(
            Bucket=BUCKET_NAME,
            Prefix='uploads/'
        )

        files = []
        for obj in response.get('Contents', []):
            if not obj['Key'].endswith('/'):  # Skip folder markers
                files.append({
                    'name': obj['Key'].split('/')[-1],
                    'key': obj['Key'],
                    'size': obj['Size'],
                    'last_modified': obj['LastModified'].isoformat()
                })

        return files
    except ClientError as e:
        logger.error(f"Failed to list files: {str(e)}")
        return []

def get_current_role():
    """Get current IAM role information"""
    try:
        sts_client = boto3.client('sts')
        identity = sts_client.get_caller_identity()
        return identity.get('Arn', 'Unknown')
    except:
        return 'Unknown'

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
