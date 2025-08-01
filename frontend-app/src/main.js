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
        this.objectTypeCheckboxes = document.querySelectorAll('input[name="objectType"]');
        this.objectTypeContainer = document.getElementById('objectTypeContainer');
        this.selectedObjectCount = document.getElementById('selectedObjectCount');
        this.clearObjectTypesBtn = document.getElementById('clearObjectTypes');
        this.selectAllObjectTypesBtn = document.getElementById('selectAllObjectTypes');

        // Modal elements
        this.addImageBtn = document.getElementById('addImageBtn');
        this.addImageModal = document.getElementById('addImageModal');
        this.addImageForm = document.getElementById('addImageForm');
        this.modalImageUrlInput = document.getElementById('modalImageUrlInput');
        this.modalIngestBtn = document.getElementById('modalIngestBtn');

        // State management for preventing API loops
        this.isLoading = false;
        this.searchTimeout = null;
        this.lastSearchParams = null;
        this.config = null;

        this.initializeEventListeners();
        this.updateConfidenceRange();
        this.toggleClearButton();

        // Load configuration and object types, then perform initial search
        this.loadConfiguration().then(() => {
            this.loadObjectTypes().then(() => {
                this.performSearch();
            });
        });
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

        // Confidence range slider - use debounced search
        this.confidenceMin.addEventListener('input', () => this.updateConfidenceRange());

        // Object type multi-select - use debounced search
        this.objectTypeCheckboxes.forEach(checkbox => {
            checkbox.addEventListener('change', () => {
                this.updateSelectedObjectCount();
                this.debouncedSearch();
            });
        });

        // Object type filter buttons
        this.clearObjectTypesBtn.addEventListener('click', () => this.clearAllObjectTypes());
        this.selectAllObjectTypesBtn.addEventListener('click', () => this.selectAllObjectTypes());

        // Add Image modal functionality
        this.addImageBtn.addEventListener('click', () => this.openAddImageModal());
        this.addImageForm.addEventListener('submit', (e) => this.handleImageSubmission(e));
    }

    // Debounced search function to prevent API loops
    debouncedSearch() {
        // Clear any existing timeout
        if (this.searchTimeout) {
            clearTimeout(this.searchTimeout);
        }

        // Set a new timeout to perform search after 300ms of inactivity
        this.searchTimeout = setTimeout(() => {
            this.performSearch();
        }, 300);
    }

    async performSearch() {
        // Prevent multiple simultaneous searches
        if (this.isLoading) {
            return;
        }

        const query = this.searchInput.value.trim();

        // Get current filter values
        const selectedObjectTypes = Array.from(this.objectTypeCheckboxes)
            .filter(cb => cb.checked)
            .map(cb => cb.value);
        const minConfidence = parseInt(this.confidenceMin.value) / 100;

        // Create search parameters object for comparison
        const currentSearchParams = {
            query,
            selectedObjectTypes: selectedObjectTypes.sort(),
            minConfidence
        };

        // Check if search parameters have actually changed
        if (this.lastSearchParams &&
            JSON.stringify(currentSearchParams) === JSON.stringify(this.lastSearchParams)) {
            return; // Skip search if parameters haven't changed
        }

        this.lastSearchParams = currentSearchParams;
        this.showLoading();

        try {
            // Call the actual backend search API
            const results = await this.searchBackend(query, selectedObjectTypes, minConfidence);
            this.currentResults = results;
            this.displayResults(results, false);
        } catch (error) {
            console.error('Search error:', error);
            this.showAlert('Search failed. Please try again.', 'error');
            this.showEmptyState();
        }
    }

    clearSearch() {
        this.searchInput.value = '';
        this.toggleClearButton();
        this.resetFilters();
        this.performSearch();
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
        // Reset object type checkboxes
        this.objectTypeCheckboxes.forEach(checkbox => {
            checkbox.checked = false;
        });

        // Reset confidence range
        this.confidenceMin.value = 25;
        this.updateConfidenceRange();
        this.updateSelectedObjectCount();
    }

    async searchBackend(query, objectTypes = null, minConfidence = 0.25) {
        // Make API request to backend
        const response = await fetch(`/api/v1/search`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                query: query || '',
                limit: 20,
                min_confidence: minConfidence,
                filter_by_class: objectTypes
            })
        });

        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            throw new Error(errorData.detail || `Search failed with status ${response.status}`);
        }

        const searchResponse = await response.json();

        // Transform backend results to frontend format
        return searchResponse.results;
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
        card.className = 'card bg-base-100 shadow-md hover:shadow-lg transition-shadow cursor-pointer h-full flex flex-col';

        const confidencePercent = Math.round(result.confidence * 100);
        const badgeColor = result.type === 'object' ? 'badge-secondary' : 'badge-primary';

        // Fixed height for consistent image heights
        const fixedHeight = 200; // Fixed height in pixels

        // Create image element with clipping for objects
        let imageElement;
        if (result.type === 'object' && result.bounding_box) {
            // For objects, show full image as background with clipped object overlay
            const { x1, y1, x2, y2 } = result.bounding_box;
            const { width, height } = result.dimensions;
            
            // Calculate percentages for CSS object-position
            const leftPercent = (x1 / width) * 100;
            const topPercent = (y1 / height) * 100;
            const rightPercent = ((width - x2) / width) * 100;
            const bottomPercent = ((height - y2) / height) * 100;
            
            imageElement = `
                <div class="relative overflow-hidden" style="height: ${fixedHeight}px;">
                    <!-- Background image (semi-transparent) -->
                    <img
                        src="${result.url}"
                        alt="Background"
                        class="w-full h-full object-cover opacity-30"
                        loading="lazy"
                    />
                    <!-- Clipped object overlay -->
                    <div class="absolute inset-0">
                        <img
                            src="${result.url}"
                            alt="${result.object_type || 'Object'}"
                            class="w-full h-full object-cover border-2 border-primary"
                            style="object-position: ${leftPercent}% ${topPercent}%; clip-path: inset(${topPercent}% ${rightPercent}% ${bottomPercent}% ${leftPercent}%);"
                            loading="lazy"
                        />
                    </div>
                </div>
            `;
        } else {
            // For entire images, use fixed height with aspect ratio preserved
            imageElement = `
                <img
                    src="${result.url}"
                    alt="${result.object_type || 'Image'}"
                    class="h-full object-contain"
                    style="height: ${fixedHeight}px; width: auto;"
                    loading="lazy"
                />
            `;
        }

        card.innerHTML = `
            <figure class="flex justify-center" style="height: ${fixedHeight}px;">
                ${imageElement}
            </figure>
            <div class="card-body p-3 flex-grow">
                <div class="flex justify-between items-start mb-2">
                    <div class="badge ${badgeColor} badge-sm">
                        ${result.type === 'object' ? 'Object' : 'Image'}
                    </div>
                    ${result.confidence < 1 ? `<div class="badge badge-outline badge-sm">${confidencePercent}%</div>` : ''}
                </div>
                ${result.object_type ? `<p class="text-xs text-base-content/70 capitalize">${result.object_type}</p>` : ''}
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
        
        // Create image element for modal
        let modalImageElement;
        if (result.type === 'object' && result.bounding_box) {
            // For objects, show single image with full image as background and clipped object overlaid
            const { x1, y1, x2, y2 } = result.bounding_box;
            const { width, height } = result.dimensions;
            
            // Calculate percentages for CSS
            const leftPercent = (x1 / width) * 100;
            const topPercent = (y1 / height) * 100;
            const rightPercent = ((width - x2) / width) * 100;
            const bottomPercent = ((height - y2) / height) * 100;
            
            modalImageElement = `
                <div class="relative w-full max-w-md mx-auto max-h-[80vh] overflow-hidden">
                    <!-- Background image (semi-transparent) -->
                    <img 
                        src="${result.url}" 
                        alt="Background" 
                        class="w-full h-auto rounded-lg opacity-30 max-h-[80vh] object-contain"
                    />
                    <!-- Clipped object overlay -->
                    <div class="absolute inset-0">
                        <img
                            src="${result.url}"
                            alt="${result.object_type || 'Object'}"
                            class="w-full h-auto object-cover rounded-lg border border-primary max-h-[80vh]"
                            style="object-position: ${leftPercent}% ${topPercent}%; clip-path: inset(${topPercent}% ${rightPercent}% ${bottomPercent}% ${leftPercent}%);"
                        />
                    </div>
                </div>
            `;
        } else {
            // For entire images, show normal image with height constraint
            modalImageElement = `
                <img src="${result.url}" alt="${result.object_type || 'Image'}" class="w-full rounded-lg max-h-[80vh] object-contain" />
            `;
        }
        
        modal.innerHTML = `
            <div class="modal-box max-w-4xl">
                <form method="dialog">
                    <button class="btn btn-sm btn-circle btn-ghost absolute right-2 top-2">✕</button>
                </form>
                <figure class="mb-4">
                    ${modalImageElement}
                </figure>
                <div class="space-y-2">
                    <h3 class="font-bold text-lg">${result.type === 'object' ? 'Detected Object' : 'Image'}</h3>
                    ${result.object_type ? `<p><strong>Object Type:</strong> ${result.object_type}</p>` : ''}
                    ${result.confidence < 1 ? `<p><strong>Confidence:</strong> ${Math.round(result.confidence * 100)}%</p>` : ''}
                    <p><strong>Dimensions:</strong> ${result.dimensions.width} × ${result.dimensions.height}</p>
                    ${result.bounding_box ? `<p><strong>Bounding Box:</strong> (${result.bounding_box.x1}, ${result.bounding_box.y1}) to (${result.bounding_box.x2}, ${result.bounding_box.y2})</p>` : ''}
                    ${result.bounding_box ? `<p class="text-sm text-base-content/70"><em>Background shows full image context, highlighted object has primary border</em></p>` : ''}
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
        this.debouncedSearch();
    }

    updateSelectedObjectCount() {
        const selectedCount = Array.from(this.objectTypeCheckboxes).filter(cb => cb.checked).length;
        this.selectedObjectCount.textContent = `${selectedCount} selected`;
        
        // Update button states
        this.clearObjectTypesBtn.disabled = selectedCount === 0;
        this.selectAllObjectTypesBtn.disabled = selectedCount === this.objectTypeCheckboxes.length;
    }

    clearAllObjectTypes() {
        this.objectTypeCheckboxes.forEach(checkbox => {
            checkbox.checked = false;
        });
        this.updateSelectedObjectCount();
        this.debouncedSearch();
    }

    selectAllObjectTypes() {
        this.objectTypeCheckboxes.forEach(checkbox => {
            checkbox.checked = true;
        });
        this.updateSelectedObjectCount();
        this.debouncedSearch();
    }



    async loadConfiguration() {
        try {
            const response = await fetch('/api/v1/config');
            if (!response.ok) {
                throw new Error(`Failed to fetch configuration: ${response.status}`);
            }
            this.config = await response.json();

            // Enable/disable ingest functionality based on config
            if (this.config.enable_ingest) {
                this.addImageBtn.style.display = '';
                this.addImageModal.style.display = '';
            } else {
                this.addImageBtn.style.display = 'none';
                this.addImageModal.style.display = 'none';
            }
        } catch (error) {
            console.error('Failed to load configuration:', error);
            // If loading fails, keep ingest functionality disabled
            this.addImageBtn.style.display = 'none';
            this.addImageModal.style.display = 'none';
        }
    }

    async loadObjectTypes() {
        try {
            const response = await fetch('/api/v1/search/object_types');
            if (!response.ok) {
                throw new Error(`Failed to fetch object types: ${response.status}`);
            }

            const data = await response.json();
            this.populateObjectTypeFilter(data.values);
        } catch (error) {
            console.error('Failed to load object types:', error);
            // If loading fails, keep the existing hardcoded options
        }
    }



    populateObjectTypeFilter(objectTypes) {
        // Clear existing checkboxes
        this.objectTypeContainer.innerHTML = '';

        // Add new checkboxes based on backend data
        objectTypes.forEach(objectType => {
            const label = document.createElement('label');
            label.className = 'flex items-center gap-2 px-3 py-2 rounded-full border border-base-300 hover:border-primary hover:bg-base-200 transition-all cursor-pointer text-sm';

            const input = document.createElement('input');
            input.type = 'checkbox';
            input.className = 'checkbox checkbox-primary checkbox-xs';
            input.value = objectType.value;
            input.name = 'objectType';

            const objectName = document.createElement('span');
            objectName.className = 'font-medium capitalize';
            objectName.textContent = objectType.value;

            const countSpan = document.createElement('span');
            countSpan.className = 'text-xs text-base-content/60 bg-base-300 px-1.5 py-0.5 rounded-full';
            countSpan.textContent = objectType.count;

            // Add event listener for the new checkbox
            input.addEventListener('change', () => {
                this.updateSelectedObjectCount();
                this.debouncedSearch();
            });

            label.appendChild(input);
            label.appendChild(objectName);
            label.appendChild(countSpan);
            this.objectTypeContainer.appendChild(label);
        });

        // Update the reference to checkboxes
        this.objectTypeCheckboxes = document.querySelectorAll('input[name="objectType"]');
        this.updateSelectedObjectCount();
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

        // Check if ingest is enabled
        if (!this.config || !this.config.enable_ingest) {
            this.showAlert('Ingest functionality is disabled', 'error');
            return;
        }

        const url = this.modalImageUrlInput.value.trim();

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
                    url: url
                })
            });

            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.detail || 'Failed to add image');
            }

            const result = await response.json();

            // Show a success message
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