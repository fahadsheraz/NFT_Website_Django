// Main JavaScript for NFT Investment Platform

document.addEventListener('DOMContentLoaded', function() {
    // Initialize Bootstrap tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Initialize Bootstrap popovers
    var popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    var popoverList = popoverTriggerList.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });

    // Navbar scroll effect
    const navbar = document.querySelector('.navbar');
    if (navbar) {
        window.addEventListener('scroll', function() {
            if (window.scrollY > 50) {
                navbar.classList.add('scrolled');
            } else {
                navbar.classList.remove('scrolled');
            }
        });
    }

    // Header scroll effect
    const header = document.querySelector('.header');
    
    if (header) {
        window.addEventListener('scroll', function() {
            if (window.scrollY > 50) {
                header.classList.add('scrolled');
            } else {
                header.classList.remove('scrolled');
            }
        });
    }

    // Add active class to current nav item
    const currentLocation = location.pathname;
    const navLinks = document.querySelectorAll('.nav-link');
    
    navLinks.forEach(link => {
        const linkPath = link.getAttribute('href');
        
        if (linkPath === currentLocation || 
            (linkPath !== '/' && currentLocation.startsWith(linkPath))) {
            link.classList.add('active');
        }
    });

    // Scroll animation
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

    // Investment calculator
    const investmentCalculator = document.getElementById('investment-calculator');
    if (investmentCalculator) {
        const amountInput = document.getElementById('investment-amount');
        const roiInput = document.getElementById('investment-roi');
        const durationInput = document.getElementById('investment-duration');
        const dailyProfitOutput = document.getElementById('daily-profit');
        const totalProfitOutput = document.getElementById('total-profit');
        
        function calculateProfit() {
            const amount = parseFloat(amountInput.value) || 0;
            const roi = parseFloat(roiInput.value) || 0;
            const duration = parseInt(durationInput.value) || 0;
            
            const dailyProfit = (amount * (roi / 100)) / 30; // Assuming monthly ROI
            const totalProfit = dailyProfit * duration;
            
            dailyProfitOutput.textContent = dailyProfit.toFixed(2);
            totalProfitOutput.textContent = totalProfit.toFixed(2);
        }
        
        amountInput.addEventListener('input', calculateProfit);
        roiInput.addEventListener('input', calculateProfit);
        durationInput.addEventListener('input', calculateProfit);
        
        // Initial calculation
        calculateProfit();
    }

    // NFT price animation
    const nftPrices = document.querySelectorAll('.price span');
    if (nftPrices.length > 0) {
        setInterval(() => {
            nftPrices.forEach(price => {
                const currentPrice = parseFloat(price.textContent);
                const change = currentPrice * (Math.random() * 0.01 - 0.005); // -0.5% to +0.5%
                const newPrice = currentPrice + change;
                
                price.textContent = newPrice.toFixed(3);
                price.classList.add('price-changed');
                
                setTimeout(() => {
                    price.classList.remove('price-changed');
                }, 500);
            });
        }, 5000);
    }

    // Countdown timer
    const countdownElement = document.getElementById('auction-countdown');
    if (countdownElement) {
        // Set the countdown to 24 hours from now
        const countDownDate = new Date().getTime() + (24 * 60 * 60 * 1000);
        
        const countdownTimer = setInterval(function() {
            const now = new Date().getTime();
            const distance = countDownDate - now;
            
            const hours = Math.floor((distance % (1000 * 60 * 60 * 24)) / (1000 * 60 * 60));
            const minutes = Math.floor((distance % (1000 * 60 * 60)) / (1000 * 60));
            const seconds = Math.floor((distance % (1000 * 60)) / 1000);
            
            countdownElement.innerHTML = hours + "h " + minutes + "m " + seconds + "s";
            
            if (distance < 0) {
                clearInterval(countdownTimer);
                countdownElement.innerHTML = "Auction ended";
            }
        }, 1000);
    }

    // Form validation
    const forms = document.querySelectorAll('.needs-validation');
    
    Array.from(forms).forEach(form => {
        form.addEventListener('submit', event => {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            
            form.classList.add('was-validated');
        }, false);
    });

    // Copy referral link
    const copyReferralBtn = document.getElementById('copy-referral-link');
    if (copyReferralBtn) {
        copyReferralBtn.addEventListener('click', function() {
            const referralLink = document.getElementById('referral-link');
            
            // Create a temporary input element
            const tempInput = document.createElement('input');
            tempInput.value = referralLink.textContent;
            document.body.appendChild(tempInput);
            
            // Select and copy the text
            tempInput.select();
            document.execCommand('copy');
            
            // Remove the temporary element
            document.body.removeChild(tempInput);
            
            // Update button text temporarily
            const originalText = this.textContent;
            this.textContent = 'Copied!';
            
            setTimeout(() => {
                this.textContent = originalText;
            }, 2000);
        });
    }

    // Mobile menu toggle
    const mobileMenuToggle = document.querySelector('.mobile-menu-toggle');
    const navbarCollapse = document.querySelector('.navbar-collapse');
    
    if (mobileMenuToggle && navbarCollapse) {
        mobileMenuToggle.addEventListener('click', function() {
            this.classList.toggle('active');
        });
        
        // Close mobile menu when clicking outside
        document.addEventListener('click', function(event) {
            if (!navbarCollapse.contains(event.target) && 
                !mobileMenuToggle.contains(event.target) && 
                navbarCollapse.classList.contains('show')) {
                mobileMenuToggle.click();
            }
        });
    }

    // Notification dropdown
    const notificationDropdown = document.getElementById('notification-dropdown');
    if (notificationDropdown) {
        const markAllReadBtn = document.getElementById('mark-all-read');
        const notificationItems = notificationDropdown.querySelectorAll('.dropdown-item');
        
        markAllReadBtn.addEventListener('click', function() {
            notificationItems.forEach(item => {
                item.classList.remove('unread');
            });
            
            // Update notification badge
            const badge = document.querySelector('.notification-badge');
            if (badge) {
                badge.textContent = '0';
                badge.style.display = 'none';
            }
        });
    }

    // File input preview
    const fileInputs = document.querySelectorAll('.custom-file-input');
    
    fileInputs.forEach(input => {
        input.addEventListener('change', function() {
            const fileName = this.files[0].name;
            const label = this.nextElementSibling;
            
            label.textContent = fileName;
            
            // Image preview if it's an image
            if (this.files[0].type.match('image.*')) {
                const reader = new FileReader();
                const preview = document.querySelector('.file-preview');
                
                if (preview) {
                    reader.onload = function(e) {
                        preview.src = e.target.result;
                        preview.style.display = 'block';
                    }
                    
                    reader.readAsDataURL(this.files[0]);
                }
            }
        });
    });

    // Wallet address copy
    const walletAddressCopy = document.querySelectorAll('.wallet-address-copy');
    
    walletAddressCopy.forEach(button => {
        button.addEventListener('click', function() {
            const walletAddress = this.previousElementSibling.textContent;
            
            navigator.clipboard.writeText(walletAddress).then(() => {
                // Show success message
                const originalHTML = this.innerHTML;
                this.innerHTML = '<i class="fas fa-check"></i> Copied!';
                
                setTimeout(() => {
                    this.innerHTML = originalHTML;
                }, 2000);
            });
        });
    });

    // Chart initialization (if Chart.js is included)
    if (typeof Chart !== 'undefined') {
        // Investment performance chart
        const investmentChartEl = document.getElementById('investment-chart');
        if (investmentChartEl) {
            const ctx = investmentChartEl.getContext('2d');
            
            const gradientFill = ctx.createLinearGradient(0, 0, 0, 400);
            gradientFill.addColorStop(0, 'rgba(108, 92, 231, 0.3)');
            gradientFill.addColorStop(1, 'rgba(108, 92, 231, 0)');
            
            const investmentChart = new Chart(ctx, {
                type: 'line',
                data: {
                    labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
                    datasets: [{
                        label: 'Investment Performance',
                        data: [0, 10, 25, 30, 50, 80, 120, 150, 180, 220, 280, 350],
                        borderColor: '#6c5ce7',
                        backgroundColor: gradientFill,
                        tension: 0.4,
                        fill: true,
                        pointBackgroundColor: '#6c5ce7',
                        pointBorderColor: '#fff',
                        pointBorderWidth: 2,
                        pointRadius: 6,
                        pointHoverRadius: 8
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            display: false
                        },
                        tooltip: {
                            mode: 'index',
                            intersect: false,
                            backgroundColor: '#2d3436',
                            titleColor: '#fff',
                            bodyColor: '#fff',
                            borderColor: '#6c5ce7',
                            borderWidth: 1,
                            padding: 15,
                            displayColors: false,
                            callbacks: {
                                label: function(context) {
                                    return `$${context.parsed.y}`;
                                }
                            }
                        }
                    },
                    scales: {
                        x: {
                            grid: {
                                display: false
                            }
                        },
                        y: {
                            beginAtZero: true,
                            grid: {
                                color: 'rgba(0, 0, 0, 0.05)'
                            }
                        }
                    }
                }
            });
        }
        
        // NFT Market Activity Chart
        const marketChartEl = document.getElementById('market-activity-chart');
        if (marketChartEl) {
            const ctx = marketChartEl.getContext('2d');
            
            const marketChart = new Chart(ctx, {
                type: 'bar',
                data: {
                    labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
                    datasets: [{
                        label: 'Sales',
                        data: [12, 19, 15, 25, 22, 30],
                        backgroundColor: '#6c5ce7'
                    }, {
                        label: 'Listings',
                        data: [15, 25, 20, 30, 28, 35],
                        backgroundColor: '#00d2d3'
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            position: 'top'
                        }
                    },
                    scales: {
                        x: {
                            grid: {
                                display: false
                            }
                        },
                        y: {
                            beginAtZero: true,
                            grid: {
                                color: 'rgba(0, 0, 0, 0.05)'
                            }
                        }
                    }
                }
            });
        }
    }

    // Add floating animation to selected elements
    const floatElements = document.querySelectorAll('.hero-image, .nft-card');
    
    floatElements.forEach((element, index) => {
        element.classList.add('float-animation');
        // Stagger the animations
        element.style.animationDelay = (index * 0.2) + 's';
    });
    
    // Add pulse animation to buttons
    const pulseElements = document.querySelectorAll('.btn-primary');
    
    pulseElements.forEach((element, index) => {
        element.classList.add('pulse-animation');
        // Stagger the animations
        element.style.animationDelay = (index * 0.3) + 's';
    });
    
    // Add glow animation to featured elements
    const glowElements = document.querySelectorAll('.featured, .plan-card.featured');
    
    glowElements.forEach(element => {
        element.classList.add('glow-animation');
    });

    // Notification counter simulation
    const notificationCount = document.getElementById('notification-count');
    
    if (notificationCount) {
        // Simulate random notifications (for demo purposes)
        const randomCount = Math.floor(Math.random() * 5);
        notificationCount.textContent = randomCount;
        
        if (randomCount === 0) {
            notificationCount.style.display = 'none';
        }
    }

    // Add smooth scrolling to all links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            
            const targetId = this.getAttribute('href');
            
            if (targetId === '#') return;
            
            const targetElement = document.querySelector(targetId);
            
            if (targetElement) {
                window.scrollTo({
                    top: targetElement.offsetTop - 100,
                    behavior: 'smooth'
                });
            }
        });
    });

    // Dashboard Sidebar Toggle
    const sidebarToggle = document.querySelector('.sidebar-toggle');
    const sidebar = document.querySelector('.dashboard-sidebar');
    const sidebarOverlay = document.getElementById('sidebarOverlay');
    
    if (sidebarToggle && sidebar && sidebarOverlay) {
        sidebarToggle.addEventListener('click', function() {
            sidebar.classList.remove('show');
            sidebarOverlay.classList.remove('show');
        });
        
        sidebarOverlay.addEventListener('click', function() {
            sidebar.classList.remove('show');
            sidebarOverlay.classList.remove('show');
        });
        
        // Mobile menu toggle
        const mobileMenuToggle = document.querySelector('.mobile-menu-toggle');
        if (mobileMenuToggle) {
            mobileMenuToggle.addEventListener('click', function() {
                sidebar.classList.add('show');
                sidebarOverlay.classList.add('show');
            });
        }
    }
}); 