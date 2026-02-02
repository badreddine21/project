// Smart Business Dashboard - JavaScript

// File Upload Handler
document.getElementById('uploadForm')?.addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const formData = new FormData(e.target);
    const statusDiv = document.getElementById('uploadStatus');
    
    // Show loading state
    statusDiv.innerHTML = '<div class="alert alert-info">Uploading and processing file... Please wait.</div>';
    
    try {
        const response = await fetch('/upload', {
            method: 'POST',
            body: formData
        });
        
        const result = await response.json();
        
        if (result.success) {
            // Show success message with cleaning summary
            statusDiv.innerHTML = `
                <div class="alert alert-success">
                    <p><strong>File uploaded successfully!</strong></p>
                    <p>Cleaning summary:</p>
                    <ul>
                        <li>Original rows: ${result.cleaning_summary.original_rows}</li>
                        <li>Removed duplicates: ${result.cleaning_summary.removed_duplicates}</li>
                        <li>Fixed missing values: ${Object.keys(result.cleaning_summary.missing_values_fixed || {}).length} columns</li>
                        <li>Final rows: ${result.cleaning_summary.final_rows}</li>
                    </ul>
                </div>
            `;
            
            // Redirect to view the file after 2 seconds
            setTimeout(() => {
                window.location.href = '/view/' + result.file_id;
            }, 2000);
        } else {
            statusDiv.innerHTML = `<div class="alert alert-error">Error: ${result.error}</div>`;
        }
    } catch (error) {
        statusDiv.innerHTML = `<div class="alert alert-error">Error uploading file: ${error.message}</div>`;
    }
});

// Add Comment Function
async function addComment() {
    const commentText = document.getElementById('commentText').value;
    
    if (!commentText.trim()) {
        alert('Please enter a comment');
        return;
    }
    
    try {
        const response = await fetch('/add_comment', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                file_id: currentFileId,
                comment: commentText
            })
        });
        
        const result = await response.json();
        
        if (result.success) {
            // Add new comment to the list
            const commentsContainer = document.getElementById('commentsContainer');
            const newComment = document.createElement('div');
            newComment.className = 'comment';
            newComment.innerHTML = `
                <div class="comment-header">
                    <strong>${result.comment.user}</strong>
                    <span class="comment-date">${result.comment.timestamp}</span>
                </div>
                <p>${result.comment.text}</p>
            `;
            
            commentsContainer.insertBefore(newComment, commentsContainer.firstChild);
            
            // Clear textarea
            document.getElementById('commentText').value = '';
            
            // Show success message
            showNotification('Comment added successfully', 'success');
        } else {
            alert('Error adding comment: ' + result.error);
        }
    } catch (error) {
        alert('Error adding comment: ' + error.message);
    }
}

// Load Comments Function
async function loadComments(fileId) {
    try {
        const response = await fetch(`/get_comments/${fileId}`);
        const result = await response.json();
        
        if (result.success) {
            const commentsContainer = document.getElementById('commentsContainer');
            commentsContainer.innerHTML = '';
            
            result.comments.forEach(comment => {
                const commentDiv = document.createElement('div');
                commentDiv.className = 'comment';
                commentDiv.innerHTML = `
                    <div class="comment-header">
                        <strong>${comment.user}</strong>
                        <span class="comment-date">${comment.timestamp}</span>
                    </div>
                    <p>${comment.text}</p>
                `;
                commentsContainer.appendChild(commentDiv);
            });
        }
    } catch (error) {
        console.error('Error loading comments:', error);
    }
}

// Show Notification
function showNotification(message, type) {
    const notification = document.createElement('div');
    notification.className = `alert alert-${type}`;
    notification.style.position = 'fixed';
    notification.style.top = '20px';
    notification.style.right = '20px';
    notification.style.zIndex = '9999';
    notification.style.minWidth = '300px';
    notification.textContent = message;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.style.opacity = '0';
        notification.style.transition = 'opacity 0.3s';
        setTimeout(() => {
            document.body.removeChild(notification);
        }, 300);
    }, 3000);
}

// Auto-resize textarea
document.querySelectorAll('textarea').forEach(textarea => {
    textarea.addEventListener('input', function() {
        this.style.height = 'auto';
        this.style.height = (this.scrollHeight) + 'px';
    });
});

// Confirm before leaving page with unsaved changes
let hasUnsavedChanges = false;

document.querySelectorAll('input, textarea, select').forEach(element => {
    element.addEventListener('change', () => {
        hasUnsavedChanges = true;
    });
});

document.querySelectorAll('form').forEach(form => {
    form.addEventListener('submit', () => {
        hasUnsavedChanges = false;
    });
});

window.addEventListener('beforeunload', (e) => {
    if (hasUnsavedChanges) {
        e.preventDefault();
        e.returnValue = '';
    }
});

// File input styling
document.querySelectorAll('input[type="file"]').forEach(input => {
    input.addEventListener('change', function() {
        if (this.files.length > 0) {
            const fileName = this.files[0].name;
            const label = this.nextElementSibling;
            if (label && label.tagName === 'LABEL') {
                label.textContent = fileName;
            }
        }
    });
});

// Smooth scroll to elements
function scrollToElement(elementId) {
    const element = document.getElementById(elementId);
    if (element) {
        element.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
}

// Keyboard shortcuts
document.addEventListener('keydown', (e) => {
    // Ctrl/Cmd + K for search (future feature)
    if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
        e.preventDefault();
        // Future: Open search modal
    }
    
    // Escape to close modals (future feature)
    if (e.key === 'Escape') {
        // Future: Close any open modals
    }
});

// Print chart function (future enhancement)
function printChart(chartId) {
    const chart = document.getElementById(chartId);
    if (chart) {
        window.print();
    }
}

// Export data function (future enhancement)
function exportData(format) {
    console.log('Exporting data in format:', format);
    // Future: Implement data export functionality
}

// Console welcome message
console.log('%c Smart Business Dashboard ', 'background: #3498db; color: white; font-size: 16px; padding: 10px;');
console.log('%c University Bachelor Project ', 'color: #7f8c8d; font-size: 12px;');
