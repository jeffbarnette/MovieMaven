/**
 * MovieMaven search functionality
 * Handles responsive search behavior and search interactions
 */
document.addEventListener('DOMContentLoaded', function() {
    // Mobile search toggle
    const mobileSearchToggle = document.getElementById('mobile-search-toggle');
    const searchContainer = document.getElementById('navbar-search');
    const searchInput = document.querySelector('.search-input');
    
    // Toggle search on mobile devices
    if (mobileSearchToggle && searchContainer) {
        mobileSearchToggle.addEventListener('click', function(e) {
            e.stopPropagation();
            searchContainer.classList.toggle('active');
            
            // Focus the search input when opened
            if (searchContainer.classList.contains('active')) {
                setTimeout(function() {
                    if (searchInput) {
                        searchInput.focus();
                    }
                }, 100);
            }
        });
        
        // Hide search when clicking outside
        document.addEventListener('click', function(e) {
            if (searchContainer.classList.contains('active') && 
                !searchContainer.contains(e.target) && 
                e.target !== mobileSearchToggle) {
                searchContainer.classList.remove('active');
            }
        });
        
        // Prevent hiding when clicking inside search container
        searchContainer.addEventListener('click', function(e) {
            e.stopPropagation();
        });
    }
});
