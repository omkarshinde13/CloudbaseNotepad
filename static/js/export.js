document.addEventListener('DOMContentLoaded', function() {
    // Get all format radio inputs
    const formatRadios = document.querySelectorAll('input[name="format"]');
    const fileExtension = document.querySelector('.file-extension');
    const formatPreviews = document.querySelectorAll('#formatPreview > div');

    // Function to update file extension display
    function updateFileExtension(format) {
        fileExtension.textContent = '.' + format;
    }

    // Function to update preview section
    function updatePreview(format) {
        formatPreviews.forEach(preview => {
            preview.classList.remove('active');
        });
        
        const activePreview = document.querySelector('#preview-' + format);
        if (activePreview) {
            activePreview.classList.add('active');
        }
    }

    // Add event listeners to format radio buttons
    formatRadios.forEach(radio => {
        radio.addEventListener('change', function() {
            const format = this.value;
            updateFileExtension(format);
            updatePreview(format);
        });
    });

    // Initialize with default checked format
    const defaultFormat = document.querySelector('input[name="format"]:checked');
    if (defaultFormat) {
        updateFileExtension(defaultFormat.value);
        updatePreview(defaultFormat.value);
    }
}); 