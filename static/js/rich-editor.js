document.addEventListener('DOMContentLoaded', function() {
    const editorContainer = document.querySelector('.rich-editor-container');
    if (!editorContainer) return;
    
    const contentArea = document.querySelector('.note-content-input');
    if (!contentArea) return;
    
    // Initialize editor toolbar
    initializeToolbar(editorContainer, contentArea);
    
    // Focus the editor when the page loads
    setTimeout(() => {
        contentArea.focus();
    }, 100);
});

function initializeToolbar(container, contentArea) {
    // Create the toolbar
    const toolbar = document.createElement('div');
    toolbar.className = 'editor-toolbar';
    
    // Add toolbar buttons - exact match to screenshot
    const buttons = [
        { icon: 'fas fa-bold', action: 'bold', title: 'Bold' },
        { icon: 'fas fa-italic', action: 'italic', title: 'Italic' },
        { icon: 'fas fa-underline', action: 'underline', title: 'Underline' },
        { icon: 'fas fa-strikethrough', action: 'strikeThrough', title: 'Strike Through' },
        { type: 'separator' },
        { icon: 'fas fa-heading', extraClass: 'h1-btn', text: 'H₁', action: () => formatBlock('h1'), title: 'Heading 1' },
        { icon: 'fas fa-heading', extraClass: 'h2-btn', text: 'H₂', action: () => formatBlock('h2'), title: 'Heading 2' },
        { icon: 'fas fa-heading', extraClass: 'h3-btn', text: 'H₃', action: () => formatBlock('h3'), title: 'Heading 3' },
        { type: 'separator' },
        { icon: 'fas fa-list-ul', action: 'insertUnorderedList', title: 'Bullet List' },
        { icon: 'fas fa-list-ol', action: 'insertOrderedList', title: 'Numbered List' },
        { icon: 'fas fa-check-square', action: 'insertHTML', value: '<div class="task-item"><input type="checkbox"> <span contenteditable="true">Task item</span></div>', title: 'Task List' },
        { type: 'separator' },
        { icon: 'fas fa-align-left', action: 'justifyLeft', title: 'Align Left' },
        { icon: 'fas fa-align-center', action: 'justifyCenter', title: 'Align Center' },
        { icon: 'fas fa-align-right', action: 'justifyRight', title: 'Align Right' },
        { type: 'separator' },
        { icon: 'fas fa-link', action: 'createLink', title: 'Insert Link' },
        { icon: 'fas fa-code', action: 'formatBlock', value: 'pre', title: 'Code Block' },
        { type: 'separator' },
        { icon: 'fas fa-undo', action: 'undo', title: 'Undo' },
        { icon: 'fas fa-redo', action: 'redo', title: 'Redo' }
    ];
    
    // Create buttons and add to toolbar
    buttons.forEach(button => {
        if (button.type === 'separator') {
            const separator = document.createElement('div');
            separator.className = 'toolbar-separator';
            toolbar.appendChild(separator);
            return;
        }
        
        const btn = document.createElement('button');
        btn.className = 'toolbar-btn';
        if (button.extraClass) {
            btn.classList.add(button.extraClass);
        }
        if (button.text) {
            btn.innerHTML = button.text;
        } else {
            btn.innerHTML = `<i class="${button.icon}"></i>`;
        }
        btn.title = button.title || '';
        
        btn.addEventListener('click', (e) => {
            e.preventDefault();
            if (typeof button.action === 'function') {
                button.action();
            } else {
                execCommand(button.action, button.value);
            }
            // Focus back to the content area
            contentArea.focus();
        });
        
        toolbar.appendChild(btn);
    });
    
    // Add toolbar before the content area
    container.insertBefore(toolbar, contentArea);
    
    // Convert textarea to contenteditable div
    setupContentEditable(container, contentArea);
}

function setupContentEditable(container, textarea) {
    // Create the contenteditable div
    const editorDiv = document.createElement('div');
    editorDiv.className = 'rich-editor-content';
    editorDiv.contentEditable = true;
    editorDiv.innerHTML = textarea.value || '';
    
    // Hide the original textarea but keep it for form submission
    textarea.style.display = 'none';
    
    // Insert the editable div
    container.insertBefore(editorDiv, textarea.nextSibling);
    
    // Update textarea value when content changes
    editorDiv.addEventListener('input', () => {
        textarea.value = editorDiv.innerHTML;
    });
    
    // Make sure the textarea's value is updated before form submission
    const form = textarea.closest('form');
    if (form) {
        form.addEventListener('submit', () => {
            textarea.value = editorDiv.innerHTML;
        });
    }
}

function execCommand(command, value = null) {
    document.execCommand(command, false, value);
}

function formatBlock(tag) {
    execCommand('formatBlock', `<${tag}>`);
}

function createLink() {
    const url = prompt('Enter URL:');
    if (url) {
        execCommand('createLink', url);
    }
}