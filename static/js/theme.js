// Theme toggle functionality
document.addEventListener('DOMContentLoaded', () => {
  const storedTheme = localStorage.getItem('theme') || 'light';
  setTheme(storedTheme);
  
  // Add theme toggle button to header if it exists
  const headerRight = document.querySelector('.header-right');
  if (headerRight) {
    const themeToggle = document.createElement('button');
    themeToggle.classList.add('theme-toggle');
    themeToggle.setAttribute('aria-label', 'Toggle theme');
    themeToggle.innerHTML = getCurrentTheme() === 'dark' 
      ? '<i class="fas fa-sun"></i>' 
      : '<i class="fas fa-moon"></i>';
    
    themeToggle.addEventListener('click', toggleTheme);
    
    // Create a container for the theme toggle for styling purposes
    const themeToggleContainer = document.createElement('div');
    themeToggleContainer.classList.add('theme-toggle-container');
    themeToggleContainer.appendChild(themeToggle);
    
    // Insert at the beginning of the headerRight element
    headerRight.insertBefore(themeToggleContainer, headerRight.firstChild);
  }
});

function getCurrentTheme() {
  return document.documentElement.getAttribute('data-theme') || 'light';
}

function setTheme(theme) {
  document.documentElement.setAttribute('data-theme', theme);
  localStorage.setItem('theme', theme);
  
  // Update icon on theme toggle buttons if they exist
  const themeToggles = document.querySelectorAll('.theme-toggle');
  themeToggles.forEach(toggle => {
    toggle.innerHTML = theme === 'dark' ? '<i class="fas fa-sun"></i>' : '<i class="fas fa-moon"></i>';
  });
}

function toggleTheme() {
  const currentTheme = getCurrentTheme();
  const newTheme = currentTheme === 'light' ? 'dark' : 'light';
  setTheme(newTheme);
}

// Export functions for use elsewhere
window.themeUtils = {
  getCurrentTheme,
  setTheme,
  toggleTheme
};