// Taylor Made Surgical - Landing Page JavaScript
// Email signup functionality

document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('signup-form');
    const emailInput = document.getElementById('email');
    const successMessage = document.getElementById('success-message');
    
    // Handle form submission
    form.addEventListener('submit', function(e) {
        e.preventDefault();
        
        const email = emailInput.value.trim();
        
        if (!validateEmail(email)) {
            showFeedback('Please enter a valid email address.', false);
            return;
        }
        
        // Store email locally (for now - will integrate with backend later)
        saveEmail(email);
        
        // Show success message
        successMessage.style.display = 'block';
        form.reset();
        
        // Hide success message after 5 seconds
        setTimeout(function() {
            successMessage.style.display = 'none';
        }, 5000);
    });
    
    // Email validation
    function validateEmail(email) {
        const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        return re.test(email);
    }
    
    // Save email to localStorage (temporary solution)
    // In production, this would send to a backend API
    function saveEmail(email) {
        let emails = JSON.parse(localStorage.getItem('tms_subscribers') || '[]');
        
        // Check if email already exists
        if (!emails.includes(email)) {
            emails.push({
                email: email,
                timestamp: new Date().toISOString()
            });
            localStorage.setItem('tms_subscribers', JSON.stringify(emails));
            console.log('Email saved:', email);
        } else {
            console.log('Email already subscribed:', email);
        }
    }
    
    // Show feedback message
    function showFeedback(message, isSuccess) {
        // Could add more sophisticated feedback here
        if (!isSuccess) {
            emailInput.style.borderColor = '#e74c3c';
            setTimeout(function() {
                emailInput.style.borderColor = '#E0E0E0';
            }, 2000);
        }
    }
});

// Smooth scroll for navigation links
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function(e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({
                behavior: 'smooth',
                block: 'start'
            });
        }
    });
});