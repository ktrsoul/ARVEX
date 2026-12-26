const menuToggle = document.getElementById('menuToggle');
const nav = document.getElementById('nav');

menuToggle?.addEventListener('click', () => {
  const isOpen = nav.classList.toggle('open');
  menuToggle.setAttribute('aria-expanded', String(isOpen));
});

document.querySelectorAll('.nav a').forEach(link => {
  link.addEventListener('click', () => {
    nav.classList.remove('open');
    menuToggle?.setAttribute('aria-expanded', 'false');
  });
});

const revealTargets = document.querySelectorAll('.reveal:not(.is-visible)');
if ('IntersectionObserver' in window) {
  const revealObserver = new IntersectionObserver((entries, observer) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.classList.add('is-visible');
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.10, rootMargin: '0px 0px -25px 0px' });
  revealTargets.forEach(element => revealObserver.observe(element));
} else {
  revealTargets.forEach(element => element.classList.add('is-visible'));
}

const leadForm = document.getElementById('leadForm');
leadForm?.addEventListener('submit', async event => {
  event.preventDefault();
  const form = event.currentTarget;
  const button = form.querySelector('button[type="submit"]');
  const message = document.getElementById('formMessage');
  const formData = new FormData(form);
  button.disabled = true;
  button.classList.add('is-loading');
  button.querySelector('span').textContent = '…';
  message.textContent = 'Отправляем заявку…';
  message.classList.remove('is-error', 'is-success');
  try {
    const response = await fetch('/order', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        name: formData.get('name'),
        contact: formData.get('contact'),
        message: formData.get('message')
      })
    });
    const result = await response.json();
    message.textContent = result.message;
    message.classList.add(result.ok ? 'is-success' : 'is-error');
    if (result.ok) form.reset();
  } catch (error) {
    message.textContent = 'Не удалось отправить заявку. Попробуйте связаться с нами напрямую.';
    message.classList.add('is-error');
  } finally {
    button.disabled = false;
    button.classList.remove('is-loading');
    button.querySelector('span').textContent = '↗';
  }
});
