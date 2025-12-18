let navbar = document.querySelector('.header .navbar');
document.querySelector('#menu-btn').onclick = () =>{
    navbar.classList.add('active');
}
document.querySelector('#nav-close').onclick = () =>{
    navbar.classList.remove('active');
}


//----------- Toggle Search Form Updated----------------//
const searchBtn = document.getElementById('search-btn');
const closeSearch = document.getElementById('close-search');
const searchForm = document.querySelector('.search-form');

searchBtn.addEventListener('click', () => {
    searchForm.classList.add('active');
});

closeSearch.addEventListener('click', () => {
    searchForm.classList.remove('active');
});

window.onscroll=()=>{
    navbar.classList.remove('active');
    if(window.scrollY>0){
        document.querySelector('.header').classList.add('active');
    }else{
        document.querySelector('.header').classList.remove('active');
    }
};
window.onload=()=>{
    if(window.scrollY>0){
        document.querySelector('.header').classList.add('active');
    }else{
        document.querySelector('.header').classList.remove('active');
    }
};

//----------- Contact Form Submission to Python Backend----------------//
const contactForm = document.getElementById('contact-form');
const formMessage = document.getElementById('form-message');

if(contactForm) {
    contactForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const formData = new FormData(contactForm);
        
        // Debug: Log form data
        console.log('📝 Form data being submitted:');
        for (let [key, value] of formData.entries()) {
            console.log(`  ${key}: ${value}`);
        }
        
        const submitButton = contactForm.querySelector('button[type="submit"]');
        const originalButtonText = submitButton.innerHTML;
        
        // Disable submit button
        submitButton.disabled = true;
        submitButton.innerHTML = 'Sending...';
        formMessage.style.display = 'none';
        
        try {
            // Use relative URL instead of hardcoded localhost
            const response = await fetch('/contact', {
                method: 'POST',
                body: formData
            });
            
            // Check if response is ok
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            
            const data = await response.json();
            console.log('Response from server:', data);
            
            if(data.success) {
                formMessage.style.color = 'green';
                formMessage.textContent = data.message || 'We will contact you soon!';
                formMessage.style.display = 'block';
                contactForm.reset();
                console.log('✅ Form submitted successfully!');
            } else {
                formMessage.style.color = 'red';
                formMessage.textContent = data.message || 'Error submitting form. Please try again.';
                formMessage.style.display = 'block';
                console.error('❌ Form submission failed:', data.message);
            }
        } catch(error) {
            formMessage.style.color = 'red';
            formMessage.textContent = 'Connection error. Please make sure the server is running.';
            formMessage.style.display = 'block';
            console.error('❌ Contact form error:', error);
            console.error('Error details:', error.message);
        } finally {
            // Re-enable submit button
            submitButton.disabled = false;
            submitButton.innerHTML = originalButtonText;
        }
    });
}

//----------- Logout Functionality----------------//
const logoutBtn = document.getElementById('logout-btn');

if(logoutBtn) {
    logoutBtn.addEventListener('click', async () => {
        if(confirm('Are you sure you want to logout?')) {
            try {
                const response = await fetch('/api/logout', {
                    method: 'POST'
                });
                
                const data = await response.json();
                
                if(data.success) {
                    window.location.href = '/login';
                } else {
                    alert('Logout failed. Please try again.');
                }
            } catch(error) {
                console.error('Logout error:', error);
                // Redirect to login even if API call fails
                window.location.href = '/login';
            }
        }
    });
}

