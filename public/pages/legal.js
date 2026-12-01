(() => {
  const root=document.documentElement, langButton=document.getElementById("lang-toggle");
  const applyLanguage=(lang)=>{
    const value=lang==="ar"?"ar":"fr";
    root.lang=value;root.dir=value==="ar"?"rtl":"ltr";root.dataset.lang=value;
    document.querySelectorAll("[data-fr][data-ar]").forEach((node)=>{node.textContent=node.getAttribute("data-"+value)||"";});
    if(langButton)langButton.textContent=value==="ar"?"Français":"العربية";
    try{localStorage.setItem("kitn_lang",value)}catch{}
  };
  let saved="fr";try{saved=localStorage.getItem("kitn_lang")==="ar"?"ar":"fr"}catch{}
  applyLanguage(saved);langButton?.addEventListener("click",()=>applyLanguage(root.lang==="ar"?"fr":"ar"));
  const form=document.getElementById("kitn-contact-form");
  if(!form)return;
  const status=document.getElementById("form-status"),submit=form.querySelector('[type="submit"]');
  const startedAt=form.querySelector('[name="startedAt"]');if(startedAt)startedAt.value=String(Date.now());
  form.addEventListener("submit",async(event)=>{
    event.preventDefault();if(!form.reportValidity())return;
    submit.disabled=true;status.hidden=true;status.classList.remove("error");
    const values=Object.fromEntries(new FormData(form).entries());
    values.startedAt=Number(values.startedAt);
    try{
      const response=await fetch("/api/contact",{method:"POST",headers:{"Content-Type":"application/json","Accept":"application/json"},body:JSON.stringify(values),credentials:"same-origin"});
      const result=await response.json().catch(()=>({}));
      if(!response.ok)throw new Error(result.message||"Le service de contact est momentanément indisponible.");
      form.reset();if(startedAt)startedAt.value=String(Date.now());
      status.textContent=root.lang==="ar"?"تم إرسال رسالتك بنجاح. شكراً لتواصلك مع KITN.":"Votre message a bien été transmis à KITN. Merci pour votre contribution.";
      status.hidden=false;
    }catch(error){
      status.textContent=root.lang==="ar"?"تعذر إرسال الرسالة حالياً. يرجى المحاولة لاحقاً.":(error.message||"L’envoi a échoué. Veuillez réessayer ultérieurement.");
      status.classList.add("error");status.hidden=false;
    }finally{submit.disabled=false;}
  });
})();