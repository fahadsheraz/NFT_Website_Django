// Home Page JavaScript

document.addEventListener('DOMContentLoaded', function() {
    // Animate elements on scroll
    const animateElements = document.querySelectorAll('.animate-fade-in');
    
    if (animateElements.length > 0) {
        // Initial check for elements in viewport
        animateElementsInViewport();
        
        // Check on scroll
        window.addEventListener('scroll', animateElementsInViewport);
        
        function animateElementsInViewport() {
            animateElements.forEach(element => {
                if (isElementInViewport(element) && !element.classList.contains('animated')) {
                    element.classList.add('animated');
                }
            });
        }
        
        function isElementInViewport(el) {
            const rect = el.getBoundingClientRect();
            return (
                rect.top <= (window.innerHeight || document.documentElement.clientHeight) * 0.9 &&
                rect.bottom >= 0
            );
        }
    }
    
    // NFT Price Animation
    const nftPrices = document.querySelectorAll('.nft-price .price span');
    
    if (nftPrices.length > 0) {
        // Simulate live price updates
        setInterval(() => {
            nftPrices.forEach(priceElement => {
                const currentPrice = parseFloat(priceElement.textContent);
                const change = (Math.random() - 0.5) * 0.01; // Random price change between -0.5% and +0.5%
                const newPrice = (currentPrice * (1 + change)).toFixed(2);
                
                // Add animation class
                priceElement.classList.add('price-changed');
                
                // Update price
                setTimeout(() => {
                    priceElement.textContent = newPrice;
                    
                    // Remove animation class after animation completes
                    setTimeout(() => {
                        priceElement.classList.remove('price-changed');
                    }, 500);
                }, 100);
            });
        }, 5000); // Update every 5 seconds
    }
    
    // Parallax effect for hero section
    const heroSection = document.querySelector('.hero-section');
    
    if (heroSection) {
        window.addEventListener('scroll', function() {
            const scrollPosition = window.pageYOffset;
            heroSection.style.backgroundPositionY = scrollPosition * 0.5 + 'px';
        });
    }
    
    // Countdown timer for featured NFT auction
    const countdownElement = document.querySelector('.nft-countdown');
    
    if (countdownElement) {
        // Set the auction end time (24 hours from now)
        const endTime = new Date();
        endTime.setHours(endTime.getHours() + 24);
        
        // Update countdown every second
        const countdownInterval = setInterval(updateCountdown, 1000);
        
        function updateCountdown() {
            const now = new Date().getTime();
            const distance = endTime - now;
            
            // Calculate time units
            const hours = Math.floor((distance % (1000 * 60 * 60 * 24)) / (1000 * 60 * 60));
            const minutes = Math.floor((distance % (1000 * 60 * 60)) / (1000 * 60));
            const seconds = Math.floor((distance % (1000 * 60)) / 1000);
            
            // Display countdown
            countdownElement.innerHTML = `${hours}h ${minutes}m ${seconds}s`;
            
            // If countdown is finished
            if (distance < 0) {
                clearInterval(countdownInterval);
                countdownElement.innerHTML = "Auction ended";
            }
        }
    }
    
    // Investment calculator
    const investmentAmount = document.getElementById('investment-amount');
    const roiPercentage = document.getElementById('roi-percentage');
    const duration = document.getElementById('duration');
    const dailyProfit = document.getElementById('daily-profit');
    const totalProfit = document.getElementById('total-profit');
    
    if (investmentAmount && roiPercentage && duration && dailyProfit && totalProfit) {
        // Calculate profits on input change
        [investmentAmount, roiPercentage, duration].forEach(input => {
            input.addEventListener('input', calculateProfit);
        });
        
        function calculateProfit() {
            const amount = parseFloat(investmentAmount.value) || 0;
            const roi = parseFloat(roiPercentage.value) || 0;
            const days = parseInt(duration.value) || 0;
            
            const daily = (amount * (roi / 100)).toFixed(6);
            const total = (daily * days).toFixed(6);
            
            dailyProfit.textContent = daily;
            totalProfit.textContent = total;
        }
    }
    
    // Testimonial slider
    const testimonialContainer = document.querySelector('.testimonial-slider');
    
    if (testimonialContainer) {
        let currentSlide = 0;
        const testimonials = testimonialContainer.querySelectorAll('.testimonial-card');
        const totalSlides = testimonials.length;
        
        // Set up slider
        testimonials.forEach((testimonial, index) => {
            testimonial.style.transform = `translateX(${index * 100}%)`;
        });
        
        // Auto-slide every 5 seconds
        setInterval(() => {
            currentSlide = (currentSlide + 1) % totalSlides;
            updateSlider();
        }, 5000);
        
        function updateSlider() {
            testimonials.forEach((testimonial, index) => {
                testimonial.style.transform = `translateX(${(index - currentSlide) * 100}%)`;
            });
        }
    }
    
    // Mobile menu toggle
    const mobileMenuToggle = document.querySelector('.mobile-menu-toggle');
    const mobileMenu = document.querySelector('.mobile-menu');
    
    if (mobileMenuToggle && mobileMenu) {
        mobileMenuToggle.addEventListener('click', function() {
            mobileMenu.classList.toggle('active');
            this.classList.toggle('active');
        });
    }
    
    // Add hover effect to NFT cards
    const nftCards = document.querySelectorAll('.nft-card');
    
    nftCards.forEach(card => {
        card.addEventListener('mouseenter', function() {
            this.querySelector('.nft-img-container img').style.transform = 'scale(1.05)';
        });
        
        card.addEventListener('mouseleave', function() {
            this.querySelector('.nft-img-container img').style.transform = 'scale(1)';
        });
    });
}); 