// Website enquiries, without an outside form service.
// The visitor's own email app opens with the message ready to send.
// A Gmail link covers visitors who have no email app set up.
(function () {
  var TO = "david.angus.martin@gmail.com";
  var ja = document.documentElement.lang === "ja";
  var T = ja
    ? { ready: "メールアプリにメッセージを用意しました。送信ボタンを押してください。開かない場合：", gmail: "Gmailで開く", or: "、または ", end: " までご連絡ください。", cut: "（続きはメールに貼り付けてください）" }
    : { ready: "Your email app should now have this message ready. Press send there to finish. Nothing opened? ", gmail: "Open it in Gmail", or: ", or write to ", end: ".", cut: "(message shortened, please paste the rest)" };

  function label(el) {
    var l = el.closest("label");
    var s = l && l.querySelector("span");
    return (s ? s.textContent : el.name).replace(/\s*\*\s*$/, "").trim();
  }

  function wire(form, note, subject) {
    if (!form || !note) return;
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var trap = form.querySelector('[name="_honey"]');
      if (trap && trap.value) return;
      var lines = [];
      Array.prototype.forEach.call(form.elements, function (el) {
        if (!el.name || el.name.charAt(0) === "_" || el.hidden || !el.value.trim()) return;
        if (el.tagName === "SELECT" && el.value === "other") return;
        lines.push((el.dataset.otherFor ? label(form.elements[el.dataset.otherFor]) : label(el)) + ": " + el.value.trim());
      });
      var body = lines.join("\n\n");
      // Some email apps refuse very long links.
      while (encodeURIComponent(body).length > 1800) body = body.slice(0, Math.floor(body.length * 0.9));
      if (body.length < lines.join("\n\n").length) body += "\n\n" + T.cut;
      var s = encodeURIComponent(subject), b = encodeURIComponent(body.replace(/\n/g, "\r\n"));

      note.textContent = T.ready;
      var g = document.createElement("a");
      g.href = "https://mail.google.com/mail/?view=cm&fs=1&to=" + TO + "&su=" + s + "&body=" + b;
      g.target = "_blank";
      g.rel = "noopener";
      g.textContent = T.gmail;
      note.append(g, T.or);
      var m = document.createElement("a");
      m.href = "mailto:" + TO;
      m.textContent = TO;
      note.append(m, T.end);
      location.href = "mailto:" + TO + "?subject=" + s + "&body=" + b;
    });
  }

  wire(document.getElementById("sxEnquiryForm"), document.getElementById("sxFormNote"), "Project enquiry from the services page");
  wire(document.getElementById("contactForm"), document.getElementById("contactFormNote"), ja ? "ウェブサイトからのお問い合わせ" : "Message from the website");
})();
