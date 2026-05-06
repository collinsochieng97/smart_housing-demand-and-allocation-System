const navMenu = document.getElementById("nav-menu");
const navToggle = document.getElementById("nav-toggle");
const navClose = document.getElementById("nav-close");

// Open menu
navToggle.addEventListener("click", () => {
    navMenu.classList.add("show-menu");
});

// Close menu
navClose.addEventListener("click", () => {
    navMenu.classList.remove("show-menu");
});

navToggle.onclick = () => navMenu.classList.add("show-menu");
navClose.onclick = () => navMenu.classList.remove("show-menu");

// CLOSE MENU WHEN CLICKING LINK (MOBILE)
document.querySelectorAll('.nav__link').forEach(link =>
    link.addEventListener('click', () => {
        navMenu.classList.remove('show-menu');
    })
);

const counters = document.querySelectorAll('.stat-box h2');

counters.forEach(counter => {
    const updateCount = () => {
        const target = +counter.innerText.replace(/,/g,'');
        let count = 0;
        const increment = target / 100;

        const interval = setInterval(() => {
            count += increment;
            if(count >= target){
                counter.innerText = target.toLocaleString() + "+";
                clearInterval(interval);
            } else {
                counter.innerText = Math.floor(count).toLocaleString();
            }
        }, 20);
    };

    updateCount();
});
