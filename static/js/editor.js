class RichTextEditor {
    constructor(container) {
        this.container = container;
        this.setupEditor();
        this.setupToolbar();
        this.setupEventListeners();
        this.contentField = document.getElementById('content'); // Hidden form field
        this.setupAutoSave();
    }

    setupEditor() {
        // Create toolbar
        this.toolbar = document.createElement('div');
        this.toolbar.className = 'rich-editor-toolbar';
        this.container.appendChild(this.toolbar);

        // Create editable content area
        this.editorContent = document.createElement('div');
        this.editorContent.className = 'rich-editor-content';
        this.editorContent.setAttribute('contenteditable', 'true');
        this.container.appendChild(this.editorContent);

        // Initialize with any existing content
        const contentField = document.getElementById('content');
        if (contentField && contentField.value) {
            this.editorContent.innerHTML = contentField.value;
        }
    }

    setupToolbar() {
        // Text formatting
        const textGroup = document.createElement('div');
        textGroup.className = 'group';
        
        textGroup.appendChild(this.createToolbarButton('bold', 'B', 'Bold', () => this.formatText('bold')));
        textGroup.appendChild(this.createToolbarButton('italic', 'I', 'Italic', () => this.formatText('italic')));
        textGroup.appendChild(this.createToolbarButton('underline', 'U', 'Underline', () => this.formatText('underline')));
        textGroup.appendChild(this.createToolbarButton('strikethrough', 'S', 'Strikethrough', () => this.formatText('strikethrough')));
        
        this.toolbar.appendChild(textGroup);
        this.toolbar.appendChild(this.createSeparator());

        // Headings
        const headingGroup = document.createElement('div');
        headingGroup.className = 'group';
        
        headingGroup.appendChild(this.createToolbarButton('h1', 'H₁', 'Heading 1', () => this.formatBlock('h1')));
        headingGroup.appendChild(this.createToolbarButton('h2', 'H₂', 'Heading 2', () => this.formatBlock('h2')));
        headingGroup.appendChild(this.createToolbarButton('h3', 'H₃', 'Heading 3', () => this.formatBlock('h3')));
        
        this.toolbar.appendChild(headingGroup);
        this.toolbar.appendChild(this.createSeparator());

        // Lists
        const listGroup = document.createElement('div');
        listGroup.className = 'group';
        
        listGroup.appendChild(this.createToolbarButton('ul', '•', 'Bullet List', () => this.formatList('insertUnorderedList')));
        listGroup.appendChild(this.createToolbarButton('ol', '1.', 'Numbered List', () => this.formatList('insertOrderedList')));
        
        this.toolbar.appendChild(listGroup);
        this.toolbar.appendChild(this.createSeparator());

        // Alignment
        const alignGroup = document.createElement('div');
        alignGroup.className = 'group';
        
        alignGroup.appendChild(this.createToolbarButton('align-left', '≡', 'Align Left', () => this.formatAlignment('justifyLeft')));
        alignGroup.appendChild(this.createToolbarButton('align-center', '≡', 'Align Center', () => this.formatAlignment('justifyCenter')));
        alignGroup.appendChild(this.createToolbarButton('align-right', '≡', 'Align Right', () => this.formatAlignment('justifyRight')));
        
        this.toolbar.appendChild(alignGroup);
        this.toolbar.appendChild(this.createSeparator());

        // Links
        const linkGroup = document.createElement('div');
        linkGroup.className = 'group';
        
        linkGroup.appendChild(this.createToolbarButton('link', '🔗', 'Insert Link', () => this.insertLink()));
        linkGroup.appendChild(this.createToolbarButton('unlink', '🔓', 'Remove Link', () => this.removeLink()));
        
        this.toolbar.appendChild(linkGroup);
        this.toolbar.appendChild(this.createSeparator());

        // Other formatting
        const utilsGroup = document.createElement('div');
        utilsGroup.className = 'group';
        
        utilsGroup.appendChild(this.createToolbarButton('code', '<>', 'Code', () => this.formatCode()));
        utilsGroup.appendChild(this.createToolbarButton('quote', '"', 'Quote', () => this.formatBlock('blockquote')));
        utilsGroup.appendChild(this.createToolbarButton('clear', '🧹', 'Clear Formatting', () => this.clearFormatting()));
        utilsGroup.appendChild(this.createToolbarButton('undo', '↩', 'Undo', () => document.execCommand('undo')));
        utilsGroup.appendChild(this.createToolbarButton('redo', '↪', 'Redo', () => document.execCommand('redo')));
        
        this.toolbar.appendChild(utilsGroup);
    }

    createToolbarButton(name, icon, tooltip, action) {
        const button = document.createElement('button');
        button.setAttribute('type', 'button');
        button.setAttribute('data-command', name);
        button.setAttribute('title', tooltip);
        button.innerHTML = icon.includes('<') ? icon : `<i class="fas fa-${icon}"></i>`;
        button.addEventListener('click', action);
        return button;
    }

    createSeparator() {
        const separator = document.createElement('div');
        separator.className = 'separator';
        return separator;
    }

    setupEventListeners() {
        // Update hidden field when content changes
        this.editorContent.addEventListener('input', () => {
            this.updateHiddenField();
        });

        // Focus and blur events for border highlighting
        this.editorContent.addEventListener('focus', () => {
            this.container.classList.add('focused');
        });

        this.editorContent.addEventListener('blur', () => {
            this.container.classList.remove('focused');
        });

        // Form submission
        const form = this.container.closest('form');
        if (form) {
            form.addEventListener('submit', () => {
                this.updateHiddenField();
            });
        }
    }

    updateHiddenField() {
        const contentField = document.getElementById('content');
        if (contentField) {
            contentField.value = this.editorContent.innerHTML;
        }
    }

    formatText(command) {
        document.execCommand(command, false, null);
        this.editorContent.focus();
    }

    formatBlock(blockType) {
        document.execCommand('formatBlock', false, `<${blockType}>`);
        this.editorContent.focus();
    }

    formatList(command) {
        document.execCommand(command, false, null);
        this.editorContent.focus();
    }

    formatAlignment(command) {
        document.execCommand(command, false, null);
        this.editorContent.focus();
    }

    insertLink() {
        const selection = window.getSelection();
        const url = prompt('Enter URL:', 'https://');
        
        if (url && url !== 'https://') {
            document.execCommand('createLink', false, url);
        }
        this.editorContent.focus();
    }

    removeLink() {
        document.execCommand('unlink', false, null);
        this.editorContent.focus();
    }

    formatCode() {
        const selection = window.getSelection();
        if (selection.rangeCount > 0) {
            const range = selection.getRangeAt(0);
            const codeElement = document.createElement('code');
            codeElement.appendChild(range.extractContents());
            range.insertNode(codeElement);
        }
        this.editorContent.focus();
    }

    clearFormatting() {
        document.execCommand('removeFormat', false, null);
        this.editorContent.focus();
    }

    setupAutoSave() {
        // Auto-save every 10 seconds
        setInterval(() => {
            this.updateHiddenField();
            // You could also implement AJAX saving here
            console.log('Auto-saved content');
        }, 10000);
    }
}

// Initialize editor when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    const editorContainer = document.querySelector('.rich-editor-container');
    if (editorContainer) {
        const editor = new RichTextEditor(editorContainer);
    }
});