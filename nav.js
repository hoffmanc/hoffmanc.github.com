const response = await fetch("./nav.html");
const html = await response.text();

const doc = new DOMParser().parseFromString(html, "text/html");
const template = doc.querySelector("template");

const nav = template.content.cloneNode(true);

document.querySelector("nav").append(nav);
