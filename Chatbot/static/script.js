function getUserResponse() {
    var userText = $('#textInput').val();
    if (!userText.trim()) return;

    var userHTML = "<p class='userText'><span>" + userText + "</span></p>";
    $('#textInput').val("");
    $('#chatbox').append(userHTML);
    document.getElementById("chatbox").scrollTop = document.getElementById("chatbox").scrollHeight;

    var loadingHTML = "<p class='botText' id='loading'><span>Asistentul scrie<span class='dots'>.</span></span></p>";
    $('#chatbox').append(loadingHTML);
    animateDots();

    $.get("/get", {userMessage: userText}).done(function (data) {
        $('#loading').remove();
        typeBotMessage(`${data.raspuns}\n\nScor calitate: ${data.scor}/1.5\n${data.notificare}`);
    });
}

function typeBotMessage(message) {
    let i = 0;
    const botElem = $("<p class='botText'><span></span></p>");
    $('#chatbox').append(botElem);
    const span = botElem.find("span");

    function type() {
        if (i < message.length) {
            span.append(message.charAt(i));
            i++;
            setTimeout(type, 20);
        }
    }
    type();
}

function animateDots() {
    let dots = 1;
    setInterval(function () {
        const dotSpan = $('.dots');
        dotSpan.text(".".repeat((dots % 4)));
        dots++;
    }, 500);
}

$(document).ready(function () {
    var welcomeMsg = "<p class='botText'><span>Bun venit! Sunt asistentul tău bancar. Cu ce te pot ajuta astăzi?</span></p>";
    $('#chatbox').append(welcomeMsg);
});

$("#textInput").keypress(function (e) {
    if (e.which == 13) {
        getUserResponse();
    }
});

$('#buttonInput').click(function () {
    getUserResponse();
});