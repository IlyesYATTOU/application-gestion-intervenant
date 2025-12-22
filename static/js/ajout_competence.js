const Champ = document.getElementById("competences-requises"); //Recupere le contenue html
const Boutton = document.getElementById("Ajouter-competence");
let index=0;
Boutton.addEventListener("click", function () {

    const div = document.createElement("div"); //Creer un nouveau div

    div.innerHTML = `
    <label >Nom de la competence</label>
    <input type="text"
    name ="CompetencesRequises-${index}-nom"
    class = "text-white text-xl border-2 border-[#253da5] p-2 rounded-lg bg-[#00040D]">

    <label >Note /10</label>
    <input type="number"
    name ="CompetencesRequises-${index}-note"
    class = "text-white text-xl border-2 border-[#253da5] p-2 rounded-lg bg-[#00040D]">
`;
    index++; 
    Champ.appendChild(div);
})