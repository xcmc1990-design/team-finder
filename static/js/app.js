// Buttons that send a POST request to the server.
async function post(url) {
  const response = await fetch(url, {
    method: 'POST',
    headers: { 'X-CSRFToken': CSRF_TOKEN },
  });
  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.message || 'Ошибка запроса');
  }
  return data;
}

document.querySelectorAll('[data-favorite-url]').forEach((button) => {
  button.addEventListener('click', async () => {
    try {
      const data = await post(button.dataset.favoriteUrl);
      button.setAttribute('aria-pressed', String(data.favorited));
    } catch (error) {
      alert(error.message);
    }
  });
});

document.querySelectorAll('[data-action-url]').forEach((button) => {
  button.addEventListener('click', async () => {
    try {
      await post(button.dataset.actionUrl);
      window.location.reload();
    } catch (error) {
      alert(error.message);
    }
  });
});
