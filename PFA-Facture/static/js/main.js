document.addEventListener('DOMContentLoaded', () => {
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');
    const loadingOverlay = document.getElementById('loading-overlay');
    const resultSection = document.getElementById('result-section');
    const uploadSection = document.querySelector('.upload-section');
    const textPreview = document.getElementById('text-preview');
    const jsonOutput = document.getElementById('json-output');
    const downloadBtn = document.getElementById('download-btn');
    const resetBtn = document.getElementById('reset-btn');

    let currentJsonData = null;

    // Drag and Drop Events
    dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropZone.classList.add('dragover');
    });

    dropZone.addEventListener('dragleave', () => {
        dropZone.classList.remove('dragover');
    });

    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropZone.classList.remove('dragover');
        if (e.dataTransfer.files.length) {
            handleFiles(e.dataTransfer.files[0]);
        }
    });

    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length) {
            handleFiles(e.target.files[0]);
        }
    });

    async function handleFiles(file) {
        if (!file) return;

        // Reset UI
        uploadSection.classList.add('hidden');
        loadingOverlay.classList.remove('hidden');
        resultSection.classList.add('hidden');

        const formData = new FormData();
        formData.append('file', file);

        try {
            const response = await fetch('/api/upload', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || 'Upload failed');
            }

            // Success
            displayResults(data);

        } catch (error) {
            alert('Error: ' + error.message);
            resetUI();
        }
    }

    function displayResults(data) {
        loadingOverlay.classList.add('hidden');
        resultSection.classList.remove('hidden');

        textPreview.textContent = data.extracted_text_preview + (data.extracted_text_preview.length >= 500 ? '...' : '');
        currentJsonData = data.data;
        jsonOutput.textContent = JSON.stringify(data.data, null, 2);
    }

    function resetUI() {
        loadingOverlay.classList.add('hidden');
        resultSection.classList.add('hidden');
        uploadSection.classList.remove('hidden');
        fileInput.value = '';
    }

    resetBtn.addEventListener('click', resetUI);

    downloadBtn.addEventListener('click', () => {
        if (!currentJsonData) return;
        
        const dataStr = "data:text/json;charset=utf-8," + encodeURIComponent(JSON.stringify(currentJsonData, null, 2));
        const downloadAnchorNode = document.createElement('a');
        downloadAnchorNode.setAttribute("href", dataStr);
        downloadAnchorNode.setAttribute("download", "invoice_data.json");
        document.body.appendChild(downloadAnchorNode);
        downloadAnchorNode.click();
        downloadAnchorNode.remove();
    });
});
