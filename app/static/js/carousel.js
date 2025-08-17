/**
 * Enhanced carousel functionality with side arrows and dot indicators
 * Works with existing HTML structure while adding modern navigation
 */

document.addEventListener('DOMContentLoaded', function() {
    // Initialize all carousels on the page
    const carousels = document.querySelectorAll('.carousel');
    
    carousels.forEach(carousel => {
        initializeCarousel(carousel);
    });
    
    function initializeCarousel(carousel) {
        const container = carousel.querySelector('.carousel-container');
        const items = carousel.querySelectorAll('.carousel-item');
        
        if (!container || items.length === 0) return;
        
        // Fixed number of items per page based on screen size
        const itemWidth = items[0].offsetWidth + 20; // Include the gap (20px)
        let itemsPerPage = 5; // Default 5 cards per page for desktop
        
        // Adjust items per page for different screen sizes
        if (window.innerWidth <= 768) {
            itemsPerPage = 3; // 3 cards for tablet
        }
        if (window.innerWidth <= 576) {
            itemsPerPage = 2; // 2 cards for mobile
        }
        
        const totalPages = Math.ceil(items.length / itemsPerPage);
        
        // Create navigation arrows - use modern styling
        const prevArrow = document.createElement('button');
        prevArrow.className = 'carousel-nav-arrow prev-arrow';
        prevArrow.innerHTML = '<i class="fas fa-chevron-left"></i>';
        
        const nextArrow = document.createElement('button');
        nextArrow.className = 'carousel-nav-arrow next-arrow';
        nextArrow.innerHTML = '<i class="fas fa-chevron-right"></i>';
        
        // Find existing buttons if available
        const existingButtons = carousel.querySelector('.carousel-buttons');
        let prevButton = null;
        let nextButton = null;
        
        if (existingButtons) {
            prevButton = existingButtons.querySelector('.carousel-prev');
            nextButton = existingButtons.querySelector('.carousel-next');
            
            // Hide the existing buttons container since we're using our arrows
            existingButtons.style.display = 'none';
        }
        
        // Create dots container
        const dotsContainer = document.createElement('div');
        dotsContainer.className = 'carousel-dots';
        
        // Create dot indicators
        for (let i = 0; i < totalPages; i++) {
            const dot = document.createElement('span');
            dot.className = 'carousel-dot';
            dot.dataset.page = i;
            if (i === 0) {
                dot.classList.add('active');
            }
            
            dot.addEventListener('click', function() {
                goToPage(i);
            });
            
            dotsContainer.appendChild(dot);
        }
        
        // Add navigation elements to DOM
        carousel.appendChild(prevArrow);
        carousel.appendChild(nextArrow);
        carousel.appendChild(dotsContainer);
        
        // Set up smooth scrolling for the container
        container.style.transition = 'transform 0.3s ease';
        
        // Initialize state
        let currentPage = 0;
        updateNavigation();
        
        // Add event listeners to our arrows
        prevArrow.addEventListener('click', function() {
            if (currentPage > 0) {
                goToPage(currentPage - 1);
            }
        });
        
        nextArrow.addEventListener('click', function() {
            if (currentPage < totalPages - 1) {
                goToPage(currentPage + 1);
            }
        });
        
        // Also hook up existing buttons if they exist
        if (prevButton) {
            prevButton.addEventListener('click', function() {
                if (currentPage > 0) {
                    goToPage(currentPage - 1);
                }
            });
        }
        
        if (nextButton) {
            nextButton.addEventListener('click', function() {
                if (currentPage < totalPages - 1) {
                    goToPage(currentPage + 1);
                }
            });
        }
        
        // Navigation functions
        function goToPage(pageNum) {
            currentPage = pageNum;
            // Calculate the exact position to ensure no partial cards are shown
            const offset = -pageNum * (itemsPerPage * itemWidth);
            container.style.transform = `translateX(${offset}px)`;
            updateNavigation();
        }
        
        function updateNavigation() {
            // Update arrows
            prevArrow.classList.toggle('disabled', currentPage === 0);
            nextArrow.classList.toggle('disabled', currentPage === totalPages - 1);
            
            // Update dots
            const dots = dotsContainer.querySelectorAll('.carousel-dot');
            dots.forEach((dot, index) => {
                dot.classList.toggle('active', parseInt(dot.dataset.page) === currentPage);
            });
            
            // Update existing buttons if they exist
            if (prevButton) {
                prevButton.disabled = currentPage === 0;
                prevButton.classList.toggle('disabled', currentPage === 0);
            }
            
            if (nextButton) {
                nextButton.disabled = currentPage === totalPages - 1;
                nextButton.classList.toggle('disabled', currentPage === totalPages - 1);
            }
        }
        
        // Handle window resize
        window.addEventListener('resize', function() {
            // Determine new items per page based on screen width
            let newItemsPerPage = 5; // Default for desktop
            
            if (window.innerWidth <= 768) {
                newItemsPerPage = 3; // Tablet
            }
            if (window.innerWidth <= 576) {
                newItemsPerPage = 2; // Mobile
            }
            
            // If itemsPerPage changed, update dots and reset position
            if (newItemsPerPage !== itemsPerPage) {
                // Update itemsPerPage
                itemsPerPage = newItemsPerPage;
                
                // Remove old dots
                while (dotsContainer.firstChild) {
                    dotsContainer.removeChild(dotsContainer.firstChild);
                }
                
                // Recalculate pages and create new dots
                const newTotalPages = Math.ceil(items.length / itemsPerPage);
                
                for (let i = 0; i < newTotalPages; i++) {
                    const dot = document.createElement('span');
                    dot.className = 'carousel-dot';
                    dot.dataset.page = i;
                    if (i === 0) {
                        dot.classList.add('active');
                    }
                    
                    dot.addEventListener('click', function() {
                        goToPage(i);
                    });
                    
                    dotsContainer.appendChild(dot);
                }
                
                // Reset to first page
                goToPage(0);
            }
        });
        
        // Initial resize event to set correct items per page
        window.dispatchEvent(new Event('resize'));
    }
});
