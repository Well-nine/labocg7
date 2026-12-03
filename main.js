// Меню для телефона: открыть/закрыть и закрыть после выбора раздела
const burger = document.querySelector(".burger");
const menu = document.getElementById("menu");
function setMenu(open) {
  menu.classList.toggle("open", open);
  burger.setAttribute("aria-expanded", String(open));
}
burger.addEventListener("click", () => setMenu(!menu.classList.contains("open")));
menu.addEventListener("click", (e) => { if (e.target.tagName === "A") setMenu(false); });

// Подсветка пункта меню для раздела, который сейчас на экране
const links = [...menu.querySelectorAll("a")];
const sections = links.map((a) => document.querySelector(a.getAttribute("href")));
const watcher = new IntersectionObserver((entries) => {
  entries.forEach((entry) => {
    if (entry.isIntersecting) {
      links.forEach((a) => a.classList.toggle("on", a.getAttribute("href") === "#" + entry.target.id));
    }
  });
}, { rootMargin: "-45% 0px -50% 0px" });
sections.forEach((s) => s && watcher.observe(s));

// Форма обратной связи: проверка полей, в том числе наличия «@» в email
const form = document.getElementById("contact-form");
const ok = document.getElementById("form-ok");
function showError(field, text) {
  form.querySelector('[data-for="' + field.id + '"]').textContent = text;
  field.setAttribute("aria-invalid", text ? "true" : "false");
  return !text;
}
form.addEventListener("submit", (e) => {
  e.preventDefault();
  ok.hidden = true;
  const name = form.name, email = form.email, message = form.message;
  const emailValue = email.value.trim();
  const results = [
    showError(name, name.value.trim() ? "" : "Введите имя"),
    showError(email, !emailValue ? "Введите email"
      : !emailValue.includes("@") ? "В адресе должен быть символ @"
      : !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(emailValue) ? "Проверьте адрес, например name@mail.ru" : ""),
    showError(message, message.value.trim().length >= 5 ? "" : "Напишите хотя бы несколько слов"),
  ];
  if (results.every(Boolean)) {
    // Сайт статический, сервера для писем нет: открываем почтовую программу с готовым письмом
    const body = "Имя: " + name.value.trim() + "\nEmail: " + emailValue + "\n\n" + message.value.trim();
    window.location.href = "mailto:n9wman0909@gmail.com?subject=" + encodeURIComponent("Сообщение с сайта") + "&body=" + encodeURIComponent(body);
    ok.hidden = false;
    form.reset();
  }
});
