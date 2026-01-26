const Champ = document.getElementById("competences-requises"); //Recupere le contenue html
const Boutton = document.getElementById("Ajouter-competence");

    let index = Champ.querySelectorAll(".competence-entry").length;

    Boutton.addEventListener("click", function () {

    const div = document.createElement("div"); //Creer un nouveau div
    div.className = "competence-entry";

    div.innerHTML = `
    <label class="text-white text-xl mt-5">Nom de la competence</label>
    <input type="text"
    name ="CompetencesRequises-${index}-nom"
    required
    class = "text-white text-xl border-2 border-solid border-[#253da5] p-2 rounded-lg mt-2 w-auto bg-[#00040D]">
    <br>
    <label class="text-white text-xl mt-5">Note /10</label>
    <input type="number"
    name ="CompetencesRequises-${index}-note"
    min="0"
    max="10"
    required
    class = "text-white text-xl border-2 border-solid border-[#253da5] p-2 rounded-lg mt-2 w-auto bg-[#00040D]">
`;
    index++; 
    Champ.appendChild(div);
    });