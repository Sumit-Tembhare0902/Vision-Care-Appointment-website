// VisionCare — main.js

// Navbar scroll effect
const navbar = document.getElementById('navbar');
window.addEventListener('scroll', () => {
  navbar?.classList.toggle('scrolled', window.scrollY > 40);
});

// Mobile nav toggle
const navToggle = document.getElementById('navToggle');
const navLinks  = document.getElementById('navLinks');
navToggle?.addEventListener('click', () => navLinks.classList.toggle('open'));

// Sidebar mobile toggle
const sidebarToggleBtn = document.getElementById('sidebarToggle');
const sidebar = document.querySelector('.sidebar');
sidebarToggleBtn?.addEventListener('click', () => sidebar?.classList.toggle('open'));

// Fade-up on scroll
const observer = new IntersectionObserver((entries) => {
  entries.forEach(e => { if (e.isIntersecting) e.target.classList.add('visible'); });
}, { threshold: 0.12 });
document.querySelectorAll('.fade-up').forEach(el => observer.observe(el));

// Auto-dismiss flash messages after 4s
setTimeout(() => {
  document.querySelectorAll('.flash').forEach(el => el.remove());
}, 4000);

// Stagger children animation
document.querySelectorAll('[data-stagger]').forEach(parent => {
  [...parent.children].forEach((child, i) => {
    child.style.transitionDelay = `${i * 0.08}s`;
    child.classList.add('fade-up');
  });
});

// Animate stat numbers
function animateCount(el, target, duration = 1200) {
  let start = 0;
  const step = timestamp => {
    if (!start) start = timestamp;
    const progress = Math.min((timestamp - start) / duration, 1);
    el.textContent = Math.floor(progress * target);
    if (progress < 1) requestAnimationFrame(step);
  };
  requestAnimationFrame(step);
}
document.querySelectorAll('.stat-num[data-count]').forEach(el => {
  const io = new IntersectionObserver(([entry]) => {
    if (entry.isIntersecting) { animateCount(el, +el.dataset.count); io.disconnect(); }
  });
  io.observe(el);
});
