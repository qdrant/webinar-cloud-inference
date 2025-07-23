// Personal Image Catalog - Frontend JavaScript
// Handles search functionality, filters, and UI interactions

import './style.css'

class ImageCatalog {
    constructor() {
        this.searchInput = document.getElementById('searchInput');
        this.searchBtn = document.getElementById('searchBtn');
        this.clearBtn = document.getElementById('clearBtn');
        this.resultsGrid = document.getElementById('resultsGrid');
        this.resultsCount = document.getElementById('resultsCount');
        this.loadingState = document.getElementById('loadingState');
        this.emptyState = document.getElementById('emptyState');
        this.confidenceMin = document.getElementById('confidenceMin');
        this.confidenceValue = document.getElementById('confidenceValue');
        this.resultTypeCheckboxes = document.querySelectorAll('input[name="resultType"]');
        this.objectTypeCheckboxes = document.querySelectorAll('input[name="objectType"]');
        this.objectTypeButton = document.getElementById('objectTypeButton');
        this.objectTypeLabel = document.getElementById('objectTypeLabel');

        // Modal elements
        this.addImageBtn = document.getElementById('addImageBtn');
        this.addImageModal = document.getElementById('addImageModal');
        this.addImageForm = document.getElementById('addImageForm');
        this.modalImageUrlInput = document.getElementById('modalImageUrlInput');
        this.modalImageCaptionInput = document.getElementById('modalImageCaptionInput');
        this.modalIngestBtn = document.getElementById('modalIngestBtn');

        this.currentResults = [];
        this.isLoading = false;

        this.initializeEventListeners();
        this.updateObjectTypeLabel();
        this.updateConfidenceRange();
        this.toggleClearButton();
        this.showRandomImages();
    }

    initializeEventListeners() {
        // Search functionality
        this.searchBtn.addEventListener('click', () => this.performSearch());
        this.searchInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                this.performSearch();
            }
        });

        // Show/hide clear button based on input content
        this.searchInput.addEventListener('input', () => this.toggleClearButton());

        // Clear functionality
        this.clearBtn.addEventListener('click', () => this.clearSearch());

        // Example queries
        document.querySelectorAll('.example-query').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const query = e.target.getAttribute('data-query');
                this.searchInput.value = query;
                this.toggleClearButton();
                this.performSearch();
            });
        });

        // Confidence range slider
        this.confidenceMin.addEventListener('input', () => this.updateConfidenceRange());

        // Result type checkboxes
        this.resultTypeCheckboxes.forEach(checkbox => {
            checkbox.addEventListener('change', () => this.applyFilters());
        });

        // Object type multi-select
        this.objectTypeCheckboxes.forEach(checkbox => {
            checkbox.addEventListener('change', () => {
                this.updateObjectTypeLabel();
                this.applyFilters();
            });
        });

        // Add Image modal functionality
        this.addImageBtn.addEventListener('click', () => this.openAddImageModal());
        this.addImageForm.addEventListener('submit', (e) => this.handleImageSubmission(e));
    }

    async performSearch() {
        const query = this.searchInput.value.trim();
        if (!query) {
            this.showAlert('Please enter a search query', 'warning');
            return;
        }

        this.showLoading();

        try {
            // Simulate API call - replace with actual backend integration
            await this.simulateSearch(query);
        } catch (error) {
            console.error('Search error:', error);
            this.showAlert('Search failed. Please try again.', 'error');
            this.showEmptyState();
        }
    }

    clearSearch() {
        this.searchInput.value = '';
        this.toggleClearButton();
        this.currentResults = [];
        this.resetFilters();
        this.showRandomImages();
    }

    toggleClearButton() {
        const hasText = this.searchInput.value.trim().length > 0;
        if (hasText) {
            this.clearBtn.classList.remove('hidden');
        } else {
            this.clearBtn.classList.add('hidden');
        }
    }

    resetFilters() {
        // Reset result type checkboxes (check both by default)
        this.resultTypeCheckboxes.forEach(checkbox => {
            checkbox.checked = true;
        });

        // Reset object type checkboxes
        this.objectTypeCheckboxes.forEach(checkbox => {
            checkbox.checked = false;
        });
        this.updateObjectTypeLabel();

        // Reset confidence range
        this.confidenceMin.value = 25;
        this.updateConfidenceRange();
    }

    async showRandomImages() {
        this.showLoading();

        try {
            // Simulate loading random images
            await new Promise(resolve => setTimeout(resolve, 800));

            const randomResults = this.generateRandomImages();
            this.currentResults = randomResults;
            this.displayResults(randomResults, true);
        } catch (error) {
            console.error('Error loading random images:', error);
            this.showAlert('Failed to load random images', 'error');
            this.showEmptyState();
        }
    }

    generateRandomImages() {
        const results = [];
        const numResults = Math.floor(Math.random() * 15) + 10; // 10-25 random images

        const categories = [
            'nature', 'architecture', 'people', 'animals', 'food', 'technology',
            'art', 'travel', 'sports', 'music', 'fashion', 'abstract'
        ];

        for (let i = 0; i < numResults; i++) {
            const category = categories[Math.floor(Math.random() * categories.length)];
            const isObject = Math.random() > 0.7;

            results.push({
                id: `random_${i}`,
                url: `https://picsum.photos/300/200?random=${Date.now() + i}`,
                type: isObject ? 'object' : 'entire',
                confidence: isObject ? Math.random() * 0.4 + 0.6 : 1.0,
                objectType: isObject ? this.getRandomObjectType() : null,
                description: `Random ${category} image`,
                dimensions: {
                    width: 300 + Math.floor(Math.random() * 200),
                    height: 200 + Math.floor(Math.random() * 150)
                }
            });
        }

        return results;
    }

    async simulateSearch(query) {
        // Simulate API delay
        await this.search(query);

        // Generate mock results for demonstration
        const mockResults = this.generateMockResults(query);
        this.currentResults = mockResults;
        this.displayResults(mockResults, false);
    }

    async search(query, resultTypes = ['entire', 'objects'], objectTypes = null, minConfidence = 0.25) {
        // TODO: build filters
        const results = await this.qdrantClient.search(
            this.qdrantCollectionName,
            {
                query: {
                    text: query,
                    model: 'qdrant/clip-vit-b-32-vision',
                },
                using: 'clip-vit-b-32',
                limit: 20,
                with_vector: false,
                with_payload: true,
            }
        );
        console.debug(results);
    }

    generateMockResults(query) {
        const results = [];
        const numResults = Math.floor(Math.random() * 20) + 5; // 5-25 results

        for (let i = 0; i < numResults; i++) {
            const isObject = Math.random() > 0.6;
            results.push({
                id: `result_${i}`,
                url: `https://picsum.photos/300/200?random=${i + Math.floor(Math.random() * 1000)}`,
                type: isObject ? 'object' : 'entire',
                confidence: isObject ? Math.random() * 0.5 + 0.5 : 1.0, // Objects have variable confidence
                objectType: isObject ? this.getRandomObjectType() : null,
                description: this.generateDescription(query, isObject),
                dimensions: {
                    width: 300 + Math.floor(Math.random() * 200),
                    height: 200 + Math.floor(Math.random() * 150)
                }
            });
        }

        return results;
    }

    getRandomObjectType() {
        const types = ['person', 'car', 'cat', 'dog', 'bicycle', 'motorcycle', 'airplane', 'bus', 'train', 'truck'];
        return types[Math.floor(Math.random() * types.length)];
    }

    generateDescription(query, isObject) {
        if (isObject) {
            return `Detected object matching "${query}"`;
        }
        return `Image containing "${query}"`;
    }

    displayResults(results, isRandom = false) {
        this.hideLoading();
        this.hideEmptyState();

        if (results.length === 0) {
            this.showEmptyState();
            return;
        }

        this.resultsCount.textContent = results.length;
        this.resultsGrid.innerHTML = '';

        // Update results header
        const resultsHeader = document.querySelector('h2');
        if (resultsHeader) {
            resultsHeader.textContent = isRandom ? 'Random Images' : 'Search Results';
        }

        results.forEach(result => {
            const resultCard = this.createResultCard(result);
            this.resultsGrid.appendChild(resultCard);
        });
    }

    createResultCard(result) {
        const card = document.createElement('div');
        card.className = 'card bg-base-100 shadow-md hover:shadow-lg transition-shadow cursor-pointer';

        const confidencePercent = Math.round(result.confidence * 100);
        const badgeColor = result.type === 'object' ? 'badge-secondary' : 'badge-primary';

        card.innerHTML = `
            <figure class="aspect-square">
                <img
                    src="${result.url}"
                    alt="${result.description}"
                    class="w-full h-full object-cover"
                    loading="lazy"
                />
            </figure>
            <div class="card-body p-3">
                <div class="flex justify-between items-start mb-2">
                    <div class="badge ${badgeColor} badge-sm">
                        ${result.type === 'object' ? 'Object' : 'Image'}
                    </div>
                    ${result.confidence < 1 ? `<div class="badge badge-outline badge-sm">${confidencePercent}%</div>` : ''}
                </div>
                ${result.objectType ? `<p class="text-xs text-base-content/70 capitalize">${result.objectType}</p>` : ''}
                <p class="text-xs text-base-content/60 line-clamp-2">${result.description}</p>
            </div>
        `;

        // Add click handler for modal or detailed view
        card.addEventListener('click', () => this.showImageModal(result));

        return card;
    }

    showImageModal(result) {
        // Create and show modal with image details
        const modal = document.createElement('dialog');
        modal.className = 'modal';
        modal.innerHTML = `
            <div class="modal-box max-w-4xl">
                <form method="dialog">
                    <button class="btn btn-sm btn-circle btn-ghost absolute right-2 top-2">✕</button>
                </form>
                <figure class="mb-4">
                    <img src="${result.url}" alt="${result.description}" class="w-full rounded-lg" />
                </figure>
                <div class="space-y-2">
                    <h3 class="font-bold text-lg">${result.type === 'object' ? 'Detected Object' : 'Image'}</h3>
                    <p class="text-base-content/70">${result.description}</p>
                    ${result.objectType ? `<p><strong>Object Type:</strong> ${result.objectType}</p>` : ''}
                    ${result.confidence < 1 ? `<p><strong>Confidence:</strong> ${Math.round(result.confidence * 100)}%</p>` : ''}
                    <p><strong>Dimensions:</strong> ${result.dimensions.width} × ${result.dimensions.height}</p>
                </div>
            </div>
            <form method="dialog" class="modal-backdrop">
                <button>close</button>
            </form>
        `;

        document.body.appendChild(modal);
        modal.showModal();

        // Remove modal when closed
        modal.addEventListener('close', () => {
            document.body.removeChild(modal);
        });
    }

    updateConfidenceRange() {
        const minVal = parseInt(this.confidenceMin.value);
        this.confidenceValue.textContent = `${minVal}%+`;
        this.applyFilters();
    }

    updateObjectTypeLabel() {
        const selectedTypes = Array.from(this.objectTypeCheckboxes)
            .filter(cb => cb.checked)
            .map(cb => cb.value);

        if (selectedTypes.length === 0) {
            this.objectTypeLabel.textContent = 'Select object types...';
        } else if (selectedTypes.length === 1) {
            this.objectTypeLabel.textContent = selectedTypes[0];
        } else {
            this.objectTypeLabel.textContent = `${selectedTypes.length} types selected`;
        }
    }

    applyFilters() {
        if (this.currentResults.length === 0) return;

        const selectedResultTypes = Array.from(this.resultTypeCheckboxes)
            .filter(cb => cb.checked)
            .map(cb => cb.value);
        const selectedObjectTypes = Array.from(this.objectTypeCheckboxes)
            .filter(cb => cb.checked)
            .map(cb => cb.value);
        const minConfidence = parseInt(this.confidenceMin.value) / 100;

        let filteredResults = this.currentResults.filter(result => {
            // Result type filter
            if (selectedResultTypes.length > 0) {
                if (selectedResultTypes.includes('entire') && result.type === 'entire') {
                    // Allow entire images
                } else if (selectedResultTypes.includes('objects') && result.type === 'object') {
                    // Allow detected objects
                } else {
                    return false;
                }
            }

            // Object type filter (multi-select)
            if (selectedObjectTypes.length > 0 && result.objectType) {
                if (!selectedObjectTypes.includes(result.objectType)) return false;
            }

            // Confidence filter (minimum threshold)
            if (result.confidence < minConfidence) return false;

            return true;
        });

        // Check if we're showing random images (no search query)
        const isRandom = !this.searchInput.value.trim();
        this.displayResults(filteredResults, isRandom);
    }

    showLoading() {
        this.isLoading = true;
        this.loadingState.classList.remove('hidden');
        this.resultsGrid.classList.add('hidden');
        this.emptyState.classList.add('hidden');
        this.searchBtn.disabled = true;
        this.searchBtn.innerHTML = '<span class="loading loading-spinner loading-sm"></span> Searching...';
    }

    hideLoading() {
        this.isLoading = false;
        this.loadingState.classList.add('hidden');
        this.resultsGrid.classList.remove('hidden');
        this.searchBtn.disabled = false;
        this.searchBtn.innerHTML = `
            <svg xmlns="http://www.w3.org/2000/svg" class="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
            </svg>
            Search
        `;
    }

    showEmptyState() {
        this.emptyState.classList.remove('hidden');
        this.resultsGrid.classList.add('hidden');
        this.resultsCount.textContent = '0';
    }

    hideEmptyState() {
        this.emptyState.classList.add('hidden');
    }

    showAlert(message, type = 'info') {
        const alertClass = `alert-${type}`;
        const alert = document.createElement('div');
        alert.className = `alert ${alertClass} fixed top-4 right-4 w-auto max-w-sm z-50`;
        alert.innerHTML = `
            <svg xmlns="http://www.w3.org/2000/svg" class="stroke-current shrink-0 h-6 w-6" fill="none" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.964-.833-2.732 0L3.732 16.5c-.77.833.192 2.5 1.732 2.5z" />
            </svg>
            <span>${message}</span>
        `;

        document.body.appendChild(alert);

        // Auto remove after 3 seconds
        setTimeout(() => {
            if (document.body.contains(alert)) {
                document.body.removeChild(alert);
            }
        }, 3000);
    }

    openAddImageModal() {
        // Reset form
        this.addImageForm.reset();
        this.modalIngestBtn.disabled = false;
        this.modalIngestBtn.querySelector('.loading').classList.add('hidden');
        this.modalIngestBtn.querySelector('.button-text').textContent = 'Add Image';

        // Show modal
        this.addImageModal.showModal();
    }

    async handleImageSubmission(e) {
        e.preventDefault();

        const url = this.modalImageUrlInput.value.trim();
        const caption = this.modalImageCaptionInput.value.trim();

        if (!url) {
            this.showAlert('Please enter a valid image URL', 'error');
            return;
        }

        // Show loading state
        this.modalIngestBtn.disabled = true;
        this.modalIngestBtn.querySelector('.loading').classList.remove('hidden');
        this.modalIngestBtn.querySelector('.button-text').textContent = 'Adding...';

        try {
            const response = await fetch('/api/v1/ingest', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    url: url,
                    caption: caption || null
                })
            });

            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.detail || 'Failed to add image');
            }

            const result = await response.json();

            // Show success message
            this.showAlert(`Successfully added image with ${result.points_added} points!`, 'success');

            // Close modal
            this.addImageModal.close();

            // Optionally refresh the view to show the new image
            // You could add logic here to refresh the current view

        } catch (error) {
            console.error('Image ingestion error:', error);
            this.showAlert(error.message || 'Failed to add image. Please try again.', 'error');
        } finally {
            // Reset button state
            this.modalIngestBtn.disabled = false;
            this.modalIngestBtn.querySelector('.loading').classList.add('hidden');
            this.modalIngestBtn.querySelector('.button-text').textContent = 'Add Image';
        }
    }
}

// Initialize the application when DOM is loaded
let imageCatalog;
document.addEventListener('DOMContentLoaded', () => {
    imageCatalog = new ImageCatalog();

    // Make imageCatalog globally available for the HTML onclick handler
    window.imageCatalog = imageCatalog;
});