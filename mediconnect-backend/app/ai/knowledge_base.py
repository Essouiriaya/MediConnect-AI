from __future__ import annotations

import copy
import unicodedata
from urllib.parse import urlparse
from typing import Any, Final, TypedDict

__all__ = [
    "MedicalDocument",
    "MEDICAL_KNOWLEDGE_BASE",
    "CATEGORIES",
    "DISCLAIMER_FR",
    "get_all_documents",
    "get_documents_by_category",
    "search_documents_by_keyword",
    "get_document_by_id",
    "get_categories",
    "get_chunks",
    "to_chroma_payload",
    "validate_knowledge_base",
]

class MedicalDocument(TypedDict):
    """Structure d'une fiche médicale de la base de connaissances."""

    id: str
    title: str
    category: str
    keywords: list[str]
    content: str
    source: str
    source_url: str
    language: str
    content_status: str
    verification_note: str


DISCLAIMER_FR: Final[str] = (
    "Information éducative générale : elle ne remplace pas une consultation médicale "
    "et ne constitue ni un diagnostic ni un conseil personnalisé. Les symptômes et "
    "situations décrits ne permettent pas à eux seuls de poser un diagnostic. En cas "
    "de signe de gravité ou de danger immédiat, contactez les services d'urgence "
    "locaux sans attendre une réponse de l'assistant."
)

CONTENT_STATUS: Final[str] = "a_valider_par_un_professionnel_de_sante"

CAT_GENERAL: Final[str] = "Médecine générale"
CAT_CARDIO: Final[str] = "Cardiologie"
CAT_ENDO: Final[str] = "Diabète et endocrinologie"
CAT_DERMA: Final[str] = "Dermatologie"
CAT_PEDIA: Final[str] = "Pédiatrie"
CAT_GYNECO: Final[str] = "Gynécologie et santé féminine"
CAT_NEURO: Final[str] = "Neurologie"
CAT_PNEUMO: Final[str] = "Pneumologie et maladies respiratoires"
CAT_GASTRO: Final[str] = "Gastro-entérologie"
CAT_MENTAL: Final[str] = "Santé mentale et bien-être psychologique"
CAT_NUTRI: Final[str] = "Nutrition et hygiène de vie"
CAT_PREV: Final[str] = "Prévention et vaccination"
CAT_URGENCE: Final[str] = "Premiers secours et situations d'urgence"
CAT_SENIOR: Final[str] = "Santé des personnes âgées"

CATEGORIES: Final[tuple[str, ...]] = (
    CAT_GENERAL, CAT_CARDIO, CAT_ENDO, CAT_DERMA, CAT_PEDIA, CAT_GYNECO,
    CAT_NEURO, CAT_PNEUMO, CAT_GASTRO, CAT_MENTAL, CAT_NUTRI, CAT_PREV,
    CAT_URGENCE, CAT_SENIOR,
)

_REQUIRED_FIELDS: Final[tuple[str, ...]] = (
    "id", "title", "category", "keywords", "content", "source",
    "source_url", "language", "content_status", "verification_note",
)

_WHO: Final[str] = "WHO"
_NHS: Final[str] = "NHS"
_MEDLINE: Final[str] = "MedlinePlus"
_MOH_MA: Final[str] = "Ministère de la Santé et de la Protection sociale du Maroc"


# --------------------------------------------------------------------------- #
# Construction d'une fiche
# --------------------------------------------------------------------------- #

def _doc(
    doc_id: str,
    title: str,
    category: str,
    keywords: list[str],
    source: str,
    source_url: str,
    *,
    description: str,
    essentials: str,
    symptoms: str,
    risks: str,
    prevention: str,
    recommendations: str,
    alerts: str,
    note: str = "",
) -> MedicalDocument:
    """Construit une fiche normalisée à partir de ses sections textuelles.

    Le contenu est assemblé en sections séparées par une ligne vide afin de
    faciliter le découpage en chunks. Les métadonnées restent des champs
    distincts et ne sont pas mélangées au texte.
    """
    sections = (
        f"Description : {description}",
        f"Informations essentielles : {essentials}",
        f"Symptômes à connaître : {symptoms}",
        f"Facteurs de risque : {risks}",
        f"Prévention : {prevention}",
        f"Recommandations générales : {recommendations}",
        f"Signes d'alerte – consulter un médecin ou les urgences : {alerts}",
        f"Avertissement : {DISCLAIMER_FR}",
    )
    return {
        "id": doc_id,
        "title": title,
        "category": category,
        "keywords": keywords,
        "content": "\n\n".join(sections),
        "source": source,
        "source_url": source_url,
        "language": "fr",
        "content_status": CONTENT_STATUS,
        "verification_note": note or (
            "Fiche éducative non encore validée individuellement par un professionnel "
            "de santé ; vérifier le contenu et l'URL de la source avant toute diffusion "
            "au public."
        ),
    }


# --------------------------------------------------------------------------- #
# Base de connaissances
# --------------------------------------------------------------------------- #

MEDICAL_KNOWLEDGE_BASE: Final[list[MedicalDocument]] = [
    # ======================= MÉDECINE GÉNÉRALE ============================= #
    _doc(
        "MEDGEN_001",
        "Le rhume : une infection virale bénigne et fréquente",
        CAT_GENERAL,
        ["rhume", "nez bouché", "éternuements", "mal de gorge", "infection virale", "toux"],
        _NHS, "https://www.nhs.uk/conditions/common-cold/",
        description=(
            "Le rhume est une infection virale bénigne et très fréquente du nez et de la gorge, "
            "causée par de nombreux virus, notamment les rhinovirus. Il guérit le plus souvent seul "
            "en quelques jours."
        ),
        essentials=(
            "La transmission se fait par les gouttelettes émises en toussant ou en éternuant, et par "
            "les mains ou objets contaminés. Les antibiotiques sont inefficaces contre les virus. "
            "La toux peut persister plusieurs semaines après la disparition des autres symptômes."
        ),
        symptoms=(
            "Nez qui coule ou bouché, éternuements, mal de gorge, toux, maux de tête légers, fatigue "
            "et parfois une légère fièvre."
        ),
        risks=(
            "Contact avec des personnes enrhumées, vie en collectivité (crèche, école, bureau), "
            "fatigue, tabagisme et saison froide."
        ),
        prevention=(
            "Lavage fréquent des mains à l'eau et au savon, mouchoirs à usage unique, aération des "
            "pièces, éviter de se toucher le visage et limiter les contacts rapprochés lorsque l'on "
            "est malade."
        ),
        recommendations=(
            "Se reposer, boire suffisamment et nettoyer le nez avec du sérum physiologique. Demandez "
            "conseil à un pharmacien avant tout médicament, surtout chez l'enfant, la femme enceinte "
            "ou en cas de maladie chronique."
        ),
        alerts=(
            "Difficulté à respirer, douleur thoracique, forte fièvre ou fièvre qui dure plusieurs "
            "jours, douleur importante à l'oreille ou au visage, symptômes de plus de trois semaines, "
            "aggravation chez un nourrisson, une personne âgée ou une personne fragile."
        ),
    ),
    _doc(
        "MEDGEN_002",
        "La fièvre chez l'adulte : comprendre et réagir",
        CAT_GENERAL,
        ["fièvre", "température", "frissons", "infection", "thermomètre", "hyperthermie"],
        _MEDLINE, "https://medlineplus.gov/fever.html",
        description=(
            "La fièvre est une élévation de la température du corps au-dessus de la normale "
            "(environ 37 °C). C'est le plus souvent un signe que l'organisme lutte contre une "
            "infection, mais ce n'est pas une maladie en soi."
        ),
        essentials=(
            "Une température à partir d'environ 38 °C est généralement considérée comme de la fièvre. "
            "Les causes les plus fréquentes sont les infections virales ou bactériennes, mais une "
            "maladie inflammatoire, une réaction à un médicament ou un coup de chaleur peuvent aussi "
            "en être responsables. Le niveau de la fièvre ne reflète pas toujours la gravité de la cause."
        ),
        symptoms=(
            "Sensation de chaleur ou de froid avec frissons, sueurs, maux de tête, douleurs "
            "musculaires, perte d'appétit, fatigue et risque de déshydratation."
        ),
        risks=(
            "Infection récente, forte chaleur, voyage dans une région à risque (paludisme, autres "
            "infections), maladie chronique, grossesse ou affaiblissement des défenses immunitaires."
        ),
        prevention=(
            "Hygiène des mains, vaccinations à jour, bonne hydratation, protection contre la chaleur "
            "excessive et prévention des piqûres d'insectes lors des voyages."
        ),
        recommendations=(
            "Se reposer, boire régulièrement, s'habiller légèrement et mesurer la température avec un "
            "thermomètre fiable. Pour tout médicament contre la fièvre, suivez l'avis d'un médecin ou "
            "d'un pharmacien et la notice du produit."
        ),
        alerts=(
            "Fièvre avec raideur de la nuque, confusion, éruption cutanée, difficulté à respirer, "
            "douleur thoracique, douleur abdominale intense ou convulsions ; fièvre qui dure plusieurs "
            "jours ; fièvre au retour d'un voyage ; fièvre chez une personne enceinte, très âgée ou "
            "immunodéprimée."
        ),
    ),
    _doc(
        "MEDGEN_003",
        "Bon usage des antibiotiques et résistance aux antimicrobiens",
        CAT_GENERAL,
        ["antibiotiques", "résistance", "antibiorésistance", "bactéries", "automédication", "infection"],
        _WHO, "https://www.who.int/news-room/fact-sheets/detail/antimicrobial-resistance",
        description=(
            "La résistance aux antimicrobiens apparaît lorsque des bactéries, virus, champignons ou "
            "parasites ne répondent plus aux médicaments qui permettaient auparavant de les traiter. "
            "L'OMS la considère comme une menace majeure pour la santé mondiale."
        ),
        essentials=(
            "Les antibiotiques agissent uniquement contre les bactéries, pas contre les virus comme "
            "ceux du rhume ou de la grippe. Un usage inutile ou inadapté favorise l'apparition de "
            "bactéries résistantes, ce qui rend certaines infections plus longues et plus difficiles "
            "à soigner."
        ),
        symptoms=(
            "La résistance ne provoque pas de symptôme particulier : elle se manifeste par une "
            "infection qui ne s'améliore pas malgré le traitement prescrit."
        ),
        risks=(
            "Automédication, utilisation d'antibiotiques sans prescription ou restés d'un ancien "
            "traitement, traitements mal suivis, demandes d'antibiotiques pour des infections "
            "virales, hygiène insuffisante et accès limité à l'eau propre."
        ),
        prevention=(
            "Vaccination, lavage des mains, hygiène alimentaire, eau potable et respect des règles "
            "d'hygiène lors des soins. Ne pas partager ni conserver des antibiotiques pour un usage "
            "ultérieur."
        ),
        recommendations=(
            "Ne prenez des antibiotiques que s'ils ont été prescrits par un professionnel de santé après "
            "examen, et respectez sa prescription. N'arrêtez pas et ne modifiez pas un traitement "
            "prescrit sans l'avis de votre médecin."
        ),
        alerts=(
            "Fièvre persistante, aggravation malgré un traitement, plaie qui s'infecte, frissons "
            "intenses, confusion ou douleur importante : consulter rapidement."
        ),
    ),

    # ============================ CARDIOLOGIE ============================== #
    _doc(
        "CARDIO_001",
        "Comprendre l'hypertension artérielle",
        CAT_CARDIO,
        ["hypertension", "tension artérielle", "HTA", "pression artérielle", "sel", "mmHg"],
        _WHO, "https://www.who.int/news-room/fact-sheets/detail/hypertension",
        description=(
            "L'hypertension artérielle correspond à une pression trop élevée du sang sur la paroi des "
            "artères. Elle est souvent silencieuse, ce qui explique qu'on la découvre parfois tard."
        ),
        essentials=(
            "La tension s'exprime par deux chiffres (systolique / diastolique) en mmHg. Selon l'OMS, "
            "on parle d'hypertension lorsque la tension est de 140/90 mmHg ou plus, de façon répétée. "
            "Non contrôlée, elle augmente le risque d'infarctus, d'accident vasculaire cérébral (AVC), "
            "d'insuffisance cardiaque et de maladie des reins."
        ),
        symptoms=(
            "Le plus souvent aucun. Parfois maux de tête, vertiges, saignements de nez ou essoufflement "
            "lorsque la tension est très élevée, mais ces signes ne sont pas spécifiques."
        ),
        risks=(
            "Âge, antécédents familiaux, excès de sel, surpoids, sédentarité, alcool, tabac, stress "
            "chronique, certaines maladies des reins ou hormonales."
        ),
        prevention=(
            "Alimentation pauvre en sel (l'OMS recommande moins de 5 g de sel par jour chez l'adulte) "
            "et riche en fruits et légumes, activité physique régulière, poids sain, arrêt du tabac, "
            "consommation d'alcool limitée."
        ),
        recommendations=(
            "Faire mesurer sa tension régulièrement, surtout en présence de facteurs de risque. Si un "
            "traitement a été prescrit, le suivre régulièrement et ne jamais l'arrêter ou le modifier "
            "sans avis médical."
        ),
        alerts=(
            "Mal de tête brutal et intense, douleur thoracique, difficulté à respirer, trouble de la "
            "parole, faiblesse d'un côté du corps ou trouble de la vue : appeler les urgences."
        ),
    ),
    _doc(
        "CARDIO_002",
        "Infarctus du myocarde (crise cardiaque) : reconnaître les signes",
        CAT_CARDIO,
        ["infarctus", "crise cardiaque", "douleur thoracique", "myocarde", "artère coronaire", "urgence"],
        _NHS, "https://www.nhs.uk/conditions/heart-attack/",
        description=(
            "L'infarctus du myocarde survient lorsqu'une artère qui alimente le cœur est brutalement "
            "bouchée, privant une partie du muscle cardiaque d'oxygène. C'est une urgence vitale."
        ),
        essentials=(
            "Le plus souvent, un caillot se forme sur une plaque de cholestérol (athérome) dans une "
            "artère coronaire. Plus la prise en charge est rapide, plus il est possible de limiter les "
            "séquelles sur le cœur."
        ),
        symptoms=(
            "Douleur ou sensation d'oppression au centre de la poitrine, pouvant irradier vers le bras, "
            "la mâchoire, le dos ou le haut du ventre ; essoufflement, sueurs, nausées, malaise. Chez les "
            "femmes, les personnes âgées ou diabétiques, les signes peuvent être moins typiques."
        ),
        risks=(
            "Hypertension, cholestérol élevé, diabète, tabagisme, obésité, sédentarité, antécédents "
            "familiaux de maladie cardiaque précoce, âge, stress chronique."
        ),
        prevention=(
            "Ne pas fumer, adopter une alimentation équilibrée, pratiquer une activité physique "
            "régulière, contrôler tension, cholestérol et glycémie, maintenir un poids sain."
        ),
        recommendations=(
            "Connaître ces signes et ne pas attendre qu'ils passent. Éviter de se rendre soi-même à "
            "l'hôpital en cas de douleur thoracique : privilégier l'appel aux secours. Après un "
            "infarctus, suivre les traitements prescrits par le cardiologue sans les interrompre sans avis."
        ),
        alerts=(
            "Toute douleur thoracique qui dure plus de quelques minutes, ou accompagnée d'essoufflement, "
            "de sueurs, de nausées ou d'un malaise : appeler immédiatement les services d'urgence."
        ),
    ),
    _doc(
        "CARDIO_003",
        "Maladies cardiovasculaires : facteurs de risque et prévention",
        CAT_CARDIO,
        ["maladies cardiovasculaires", "cœur", "athérosclérose", "cholestérol", "prévention cardiaque", "risque cardiovasculaire"],
        _WHO, "https://www.who.int/news-room/fact-sheets/detail/cardiovascular-diseases-(cvds)",
        description=(
            "Les maladies cardiovasculaires regroupent les maladies du cœur et des vaisseaux : "
            "cardiopathie coronarienne, AVC, insuffisance cardiaque, atteinte des artères des jambes. "
            "Selon l'OMS, elles figurent parmi les premières causes de décès dans le monde."
        ),
        essentials=(
            "Elles résultent souvent de l'athérosclérose, un dépôt de graisses sur la paroi des artères "
            "qui les rétrécit progressivement. Une grande partie de ces maladies peut être prévenue en "
            "agissant sur les comportements à risque."
        ),
        symptoms=(
            "Essoufflement à l'effort, fatigue inhabituelle, gonflement des chevilles, palpitations, "
            "douleur thoracique à l'effort, vertiges. Beaucoup de cas restent silencieux jusqu'à "
            "un événement aigu."
        ),
        risks=(
            "Tabagisme, alimentation déséquilibrée, sédentarité, usage nocif de l'alcool, hypertension, "
            "diabète, cholestérol élevé, obésité, antécédents familiaux."
        ),
        prevention=(
            "Ne pas fumer, consommer fruits, légumes, légumineuses et céréales complètes, limiter sel, "
            "sucres et graisses saturées, bouger régulièrement et limiter l'alcool."
        ),
        recommendations=(
            "Faire des bilans de santé réguliers (tension, glycémie, cholestérol) et discuter avec son "
            "médecin de son risque cardiovasculaire global. Ne jamais interrompre un traitement "
            "cardiologique prescrit sans avis médical."
        ),
        alerts=(
            "Douleur thoracique, essoufflement soudain, perte de connaissance, palpitations avec malaise "
            "ou signes d'AVC (visage affaissé, faiblesse d'un bras, trouble de la parole) : urgence."
        ),
    ),

    # ===================== DIABÈTE ET ENDOCRINOLOGIE ======================= #
    _doc(
        "ENDO_001",
        "Le diabète de type 2 : comprendre la maladie",
        CAT_ENDO,
        ["diabète", "diabète de type 2", "glycémie", "insuline", "hyperglycémie", "sucre dans le sang"],
        _WHO, "https://www.who.int/news-room/fact-sheets/detail/diabetes",
        description=(
            "Le diabète de type 2 est une maladie chronique dans laquelle l'organisme utilise mal "
            "l'insuline, l'hormone qui régule le sucre (glucose) dans le sang. La glycémie devient trop "
            "élevée (hyperglycémie)."
        ),
        essentials=(
            "C'est la forme la plus fréquente de diabète. Elle évolue souvent longtemps sans symptôme. "
            "À long terme, une glycémie mal contrôlée peut abîmer les yeux, les reins, les nerfs, le cœur "
            "et les vaisseaux. Un diagnostic précoce permet de limiter ces complications."
        ),
        symptoms=(
            "Soif intense, besoin fréquent d'uriner, fatigue, vision floue, faim excessive, "
            "cicatrisation lente, infections fréquentes, perte de poids inexpliquée."
        ),
        risks=(
            "Surpoids ou obésité, sédentarité, antécédents familiaux, âge, diabète pendant une grossesse "
            "précédente, hypertension, alimentation riche en sucres et en graisses."
        ),
        prevention=(
            "Maintenir un poids sain, pratiquer une activité physique régulière (l'OMS cite au moins "
            "150 minutes par semaine d'intensité modérée chez l'adulte), manger équilibré et ne pas fumer."
        ),
        recommendations=(
            "Faire contrôler sa glycémie en présence de facteurs de risque, assurer un suivi régulier "
            "(yeux, reins, pieds) et soigner ses pieds. Tout traitement doit être décidé et ajusté par "
            "l'équipe soignante et ne doit pas être arrêté sans avis médical."
        ),
        alerts=(
            "Soif intense avec urines abondantes, vomissements, haleine fruitée, somnolence, confusion, "
            "respiration rapide ; plaie du pied qui ne guérit pas ; baisse brutale de la vision."
        ),
    ),
    _doc(
        "ENDO_002",
        "Diabète de type 1 et hypoglycémie : ce qu'il faut savoir",
        CAT_ENDO,
        ["diabète de type 1", "hypoglycémie", "insuline", "acidocétose", "glycémie basse", "auto-immune"],
        _NHS, "https://www.nhs.uk/conditions/type-1-diabetes/",
        description=(
            "Le diabète de type 1 est une maladie auto-immune dans laquelle le pancréas ne produit plus, "
            "ou presque plus, d'insuline. Il apparaît souvent chez l'enfant, l'adolescent ou le jeune "
            "adulte, mais peut survenir à tout âge."
        ),
        essentials=(
            "Il nécessite un traitement par insuline à vie, prescrit et adapté par une équipe médicale, "
            "ainsi qu'une surveillance de la glycémie. Il ne peut pas être évité par le mode de vie. "
            "Deux situations aiguës sont à connaître : l'hypoglycémie (sucre trop bas) et "
            "l'acidocétose (manque d'insuline avec acidité du sang)."
        ),
        symptoms=(
            "Au diagnostic : soif intense, urines abondantes, amaigrissement, fatigue. En hypoglycémie : "
            "tremblements, sueurs, faim, pâleur, palpitations, irritabilité, confusion."
        ),
        risks=(
            "Antécédents familiaux de diabète de type 1 ou d'autres maladies auto-immunes ; les causes "
            "exactes restent mal comprises."
        ),
        prevention=(
            "Il n'existe pas de prévention connue du diabète de type 1. On peut en revanche limiter les "
            "complications par un suivi régulier, un bon équilibre glycémique, les vaccinations "
            "recommandées et des soins attentifs des pieds."
        ),
        recommendations=(
            "La personne diabétique et ses proches doivent connaître la conduite à tenir en cas "
            "d'hypoglycémie légère (consommer rapidement du sucre, puis une collation), selon le plan "
            "fourni par l'équipe soignante. L'insuline ne doit jamais être arrêtée sans avis médical, "
            "même en cas de maladie ou de perte d'appétit."
        ),
        alerts=(
            "Perte de connaissance, convulsions ou impossibilité d'avaler lors d'une hypoglycémie ; "
            "vomissements, douleurs abdominales, respiration rapide ou haleine fruitée : urgence."
        ),
    ),
    _doc(
        "ENDO_003",
        "L'hypothyroïdie : quand la thyroïde fonctionne au ralenti",
        CAT_ENDO,
        ["hypothyroïdie", "thyroïde", "TSH", "Hashimoto", "fatigue", "iode"],
        _NHS, "https://www.nhs.uk/conditions/underactive-thyroid-hypothyroidism/",
        description=(
            "L'hypothyroïdie correspond à un fonctionnement insuffisant de la thyroïde, une glande du cou "
            "qui produit des hormones régulant l'énergie, la température et le rythme cardiaque."
        ),
        essentials=(
            "Elle est plus fréquente chez la femme et avec l'âge. Les causes principales sont une maladie "
            "auto-immune (thyroïdite de Hashimoto), un traitement ou une chirurgie de la thyroïde, ou une "
            "carence en iode. Le diagnostic repose sur une prise de sang (dosage de la TSH) demandée par "
            "un médecin. La maladie se traite efficacement."
        ),
        symptoms=(
            "Fatigue, frilosité, prise de poids, constipation, peau sèche, chute de cheveux, "
            "ralentissement, humeur triste, règles abondantes, voix rauque."
        ),
        risks=(
            "Sexe féminin, âge, antécédents familiaux ou autres maladies auto-immunes, grossesse récente, "
            "traitement antérieur de la thyroïde, carence en iode."
        ),
        prevention=(
            "Il n'existe pas de prévention spécifique pour la plupart des cas. Un apport suffisant en iode "
            "par une alimentation variée est utile, selon les recommandations locales."
        ),
        recommendations=(
            "En cas de symptômes évocateurs, consulter pour un bilan sanguin. Un traitement hormonal "
            "de substitution peut être prescrit : il est adapté par le médecin et ne doit pas être arrêté "
            "ni modifié sans avis."
        ),
        alerts=(
            "Somnolence extrême, confusion, baisse marquée de la température, ralentissement important du "
            "cœur, gonflement important du cou ou difficulté à avaler ou à respirer."
        ),
    ),

    # ============================ DERMATOLOGIE ============================= #
    _doc(
        "DERMA_001",
        "L'eczéma atopique : peau sèche et démangeaisons",
        CAT_DERMA,
        ["eczéma", "dermatite atopique", "démangeaisons", "peau sèche", "émollient", "atopie"],
        _NHS, "https://www.nhs.uk/conditions/atopic-eczema/",
        description=(
            "L'eczéma atopique est une maladie inflammatoire chronique de la peau qui provoque sécheresse, "
            "rougeurs et démangeaisons, évoluant par poussées. Il est fréquent chez l'enfant mais peut "
            "aussi toucher l'adulte."
        ),
        essentials=(
            "Il résulte d'une barrière cutanée fragile et d'une réaction immunitaire excessive, avec souvent "
            "un terrain familial (eczéma, asthme, rhume des foins). Il n'est pas contagieux."
        ),
        symptoms=(
            "Plaques rouges et sèches, démangeaisons parfois intenses surtout la nuit, peau craquelée ou "
            "suintante ; localisation fréquente dans les plis des coudes et des genoux, et sur le visage "
            "chez le nourrisson."
        ),
        risks=(
            "Antécédents familiaux d'allergie, peau sèche, savons agressifs, vêtements irritants, "
            "acariens, certains allergènes, stress, climat froid ou très sec."
        ),
        prevention=(
            "Hydrater la peau tous les jours avec un émollient, utiliser des produits doux sans parfum, "
            "éviter les déclencheurs repérés, limiter les douches très chaudes et garder les ongles courts."
        ),
        recommendations=(
            "Éviter de se gratter. Les crèmes contenant des corticoïdes ou d'autres traitements doivent "
            "être prescrits et utilisés selon les consignes d'un médecin ou d'un pharmacien."
        ),
        alerts=(
            "Plaques qui suintent, croûtes jaunâtres, douleur, fièvre (signes d'infection), vésicules "
            "groupées douloureuses, sommeil très perturbé ou absence d'amélioration."
        ),
    ),
    _doc(
        "DERMA_002",
        "L'acné : comprendre et bien prendre soin de sa peau",
        CAT_DERMA,
        ["acné", "boutons", "points noirs", "sébum", "adolescence", "peau grasse"],
        _NHS, "https://www.nhs.uk/conditions/acne/",
        description=(
            "L'acné est une affection fréquente des follicules pileux et des glandes sébacées. Elle provoque "
            "boutons, points noirs et parfois lésions inflammatoires sur le visage, le dos et la poitrine."
        ),
        essentials=(
            "Elle débute souvent à la puberté sous l'effet des hormones, qui stimulent la production de "
            "sébum. Elle n'est pas due à un manque d'hygiène. Une prise en charge adaptée limite le risque "
            "de cicatrices et le retentissement psychologique."
        ),
        symptoms=(
            "Points noirs et blancs, boutons rouges, pustules, parfois nodules ou kystes douloureux, peau "
            "grasse."
        ),
        risks=(
            "Puberté, antécédents familiaux, variations hormonales (cycle menstruel, syndrome des ovaires "
            "polykystiques), certains cosmétiques gras ou médicaments, frottements répétés."
        ),
        prevention=(
            "Nettoyer doucement la peau une à deux fois par jour avec un produit doux, éviter de percer ou "
            "presser les boutons, choisir des cosmétiques non comédogènes."
        ),
        recommendations=(
            "Demandez conseil à un pharmacien ou à un dermatologue pour choisir un traitement. Certains "
            "traitements, notamment par voie orale, exigent un suivi médical strict, en particulier chez "
            "la femme en âge d'avoir des enfants."
        ),
        alerts=(
            "Acné sévère avec nodules douloureux, cicatrices, retentissement sur le moral (tristesse, "
            "isolement) ou absence d'amélioration après plusieurs semaines de soins adaptés."
        ),
    ),
    _doc(
        "DERMA_003",
        "Soleil, rayons UV et prévention des cancers de la peau",
        CAT_DERMA,
        ["soleil", "UV", "coup de soleil", "crème solaire", "cancer de la peau", "grain de beauté", "mélanome"],
        _WHO, "https://www.who.int/news-room/fact-sheets/detail/ultraviolet-radiation",
        description=(
            "Une exposition excessive aux rayons ultraviolets (UV) du soleil ou des cabines de bronzage "
            "abîme la peau et les yeux, accélère le vieillissement cutané et augmente le risque de cancers "
            "de la peau."
        ),
        essentials=(
            "Les UV sont reconnus comme cancérogènes. Les coups de soleil, surtout dans l'enfance, "
            "augmentent le risque de cancer cutané plus tard. L'indice UV mesure l'intensité du "
            "rayonnement : à partir d'un indice de 3, une protection solaire est recommandée par l'OMS."
        ),
        symptoms=(
            "Coup de soleil : rougeur, chaleur, douleur, parfois cloques puis desquamation. À long terme : "
            "taches pigmentaires, rides précoces, grain de beauté qui se modifie."
        ),
        risks=(
            "Peau claire, nombreux grains de beauté, antécédents personnels ou familiaux de cancer de la "
            "peau, forte exposition, jeune âge, cabines UV, défenses immunitaires affaiblies."
        ),
        prevention=(
            "Éviter le soleil aux heures de midi, chercher l'ombre, porter chapeau, lunettes anti-UV et "
            "vêtements couvrants, appliquer régulièrement une crème solaire à large spectre, éviter les "
            "cabines de bronzage et protéger tout particulièrement les enfants."
        ),
        recommendations=(
            "Observer régulièrement sa peau et surveiller l'évolution des grains de beauté (règle ABCDE : "
            "asymétrie, bords irréguliers, couleurs multiples, diamètre, évolution)."
        ),
        alerts=(
            "Grain de beauté qui change, saigne ou grossit ; plaie qui ne cicatrise pas ; coup de soleil "
            "étendu avec fièvre, malaise ou cloques importantes."
        ),
    ),

    # ============================== PÉDIATRIE ============================== #
    _doc(
        "PEDIA_001",
        "La fièvre chez l'enfant : quand s'inquiéter ?",
        CAT_PEDIA,
        ["fièvre enfant", "nourrisson", "température", "convulsions fébriles", "pédiatrie", "déshydratation"],
        _NHS, "https://www.nhs.uk/conditions/fever-in-children/",
        description=(
            "Chez l'enfant, la fièvre est le plus souvent due à une infection virale bénigne. C'est un "
            "mécanisme de défense de l'organisme ; son niveau ne reflète pas toujours la gravité de la maladie."
        ),
        essentials=(
            "On parle généralement de fièvre à partir de 38 °C. L'état général de l'enfant (réactivité, "
            "hydratation, respiration) compte davantage que le chiffre de la température. Un nourrisson de "
            "moins de trois mois qui a de la fièvre doit être évalué rapidement par un médecin."
        ),
        symptoms=(
            "Peau chaude, joues rouges, frissons, irritabilité, somnolence, perte d'appétit, sueurs."
        ),
        risks=(
            "Contact avec d'autres enfants (crèche, école), vaccinations incomplètes, très jeune âge, "
            "maladie chronique."
        ),
        prevention=(
            "Vaccinations à jour, lavage des mains, aération des pièces et limitation des contacts avec "
            "des personnes malades."
        ),
        recommendations=(
            "Découvrir légèrement l'enfant, lui proposer souvent à boire et surveiller son comportement. "
            "Ne pas donner d'aspirine à un enfant sans prescription. Tout médicament doit suivre la notice "
            "adaptée à l'âge et au poids ou l'avis d'un médecin ou d'un pharmacien."
        ),
        alerts=(
            "Nourrisson de moins de trois mois avec de la fièvre ; enfant très somnolent, geignard ou "
            "difficile à réveiller ; respiration difficile ; raideur de la nuque ; taches violacées qui ne "
            "s'effacent pas à la pression ; convulsions ; signes de déshydratation ; fièvre qui dure plusieurs jours."
        ),
    ),
    _doc(
        "PEDIA_002",
        "Allaitement et alimentation du nourrisson et du jeune enfant",
        CAT_PEDIA,
        ["allaitement", "lait maternel", "diversification alimentaire", "nourrisson", "alimentation complémentaire", "croissance"],
        _WHO, "https://www.who.int/news-room/fact-sheets/detail/infant-and-young-child-feeding",
        description=(
            "L'alimentation du nourrisson et du jeune enfant influence sa croissance, son développement et "
            "sa santé future. Le lait maternel est l'aliment de référence des premiers mois."
        ),
        essentials=(
            "L'OMS recommande de commencer l'allaitement dans l'heure qui suit la naissance, de le pratiquer "
            "de façon exclusive jusqu'à 6 mois, puis d'introduire des aliments complémentaires adaptés et "
            "sûrs tout en poursuivant l'allaitement jusqu'à 2 ans ou plus."
        ),
        symptoms=(
            "Signes d'une bonne alimentation : prise de poids régulière, couches régulièrement mouillées, "
            "bébé éveillé et apaisé après les tétées. Signes de difficulté : pleurs fréquents, perte de "
            "poids, peu de couches mouillées."
        ),
        risks=(
            "Difficultés de mise au sein, prématurité, séparation mère-enfant, manque de soutien, "
            "introduction trop précoce d'autres liquides ou aliments, hygiène insuffisante des biberons."
        ),
        prevention=(
            "Soutien à l'allaitement, hygiène rigoureuse des aliments et des ustensiles, eau sûre, aliments "
            "variés à partir de 6 mois, et éviter sucre ajouté et excès de sel chez le jeune enfant."
        ),
        recommendations=(
            "Se faire accompagner par une sage-femme, un pédiatre ou une consultante en lactation. Si "
            "l'allaitement n'est pas possible, demander conseil pour le choix et la préparation du lait infantile."
        ),
        alerts=(
            "Refus répété de téter, perte de poids, signes de déshydratation, vomissements ou diarrhée "
            "persistants, jaunisse prolongée, douleur au sein avec rougeur et fièvre."
        ),
    ),
    _doc(
        "PEDIA_003",
        "Diarrhée aiguë et déshydratation chez l'enfant",
        CAT_PEDIA,
        ["diarrhée", "déshydratation", "solution de réhydratation orale", "SRO", "gastro-entérite enfant", "rotavirus"],
        _WHO, "https://www.who.int/news-room/fact-sheets/detail/diarrhoeal-disease",
        description=(
            "La diarrhée aiguë se définit par au moins trois selles liquides par jour. Chez le jeune "
            "enfant, le danger principal est la déshydratation."
        ),
        essentials=(
            "Elle est le plus souvent due à une infection (virus, bactéries, parasites) transmise par l'eau "
            "ou des aliments contaminés, ou par les mains. La réhydratation avec une solution de "
            "réhydratation orale (SRO) est le traitement de base ; il est recommandé de continuer "
            "l'alimentation et l'allaitement."
        ),
        symptoms=(
            "Selles liquides fréquentes, vomissements, fièvre possible, soif, bouche sèche, urines rares, "
            "yeux creux, pleurs sans larmes, somnolence."
        ),
        risks=(
            "Eau non potable, mauvaise hygiène, aliments mal conservés, malnutrition, très jeune âge, "
            "absence de vaccination contre le rotavirus."
        ),
        prevention=(
            "Lavage des mains au savon, eau potable, aliments bien cuits et conservés au frais, "
            "allaitement et vaccination contre le rotavirus lorsqu'elle est proposée par le calendrier "
            "vaccinal national."
        ),
        recommendations=(
            "Proposer la SRO préparée selon les instructions du sachet, par petites quantités fréquentes. "
            "Ne pas donner de médicament contre la diarrhée ni d'antibiotique sans avis médical."
        ),
        alerts=(
            "Sang dans les selles, signes de déshydratation, refus de boire, vomissements répétés, fièvre "
            "élevée, nourrisson, enfant très somnolent ou diarrhée qui dure plusieurs jours."
        ),
    ),

    # ================== GYNÉCOLOGIE ET SANTÉ FÉMININE ====================== #
    _doc(
        "GYNECO_001",
        "Le cycle menstruel et les règles",
        CAT_GYNECO,
        ["règles", "cycle menstruel", "menstruations", "syndrome prémenstruel", "dysménorrhée", "ovulation"],
        _NHS, "https://www.nhs.uk/conditions/periods/",
        description=(
            "Le cycle menstruel est le processus mensuel au cours duquel l'utérus se prépare à une éventuelle "
            "grossesse. Les règles correspondent à l'évacuation de la muqueuse utérine par le vagin."
        ),
        essentials=(
            "Le cycle commence le premier jour des règles et dure en moyenne 28 jours, avec des variations "
            "normales d'une femme à l'autre. Les règles durent généralement de 2 à 7 jours. Les cycles "
            "peuvent être irréguliers à la puberté, après un accouchement et à l'approche de la ménopause."
        ),
        symptoms=(
            "Crampes pelviennes, ballonnements, seins sensibles, fatigue, irritabilité, maux de tête, "
            "acné avant ou pendant les règles (syndrome prémenstruel)."
        ),
        risks=(
            "Des douleurs ou saignements anormaux peuvent être liés à l'endométriose, aux fibromes, au "
            "syndrome des ovaires polykystiques, à des troubles thyroïdiens ou à une grossesse."
        ),
        prevention=(
            "Hygiène de vie équilibrée, activité physique, sommeil régulier, suivi gynécologique et "
            "notation de ses cycles pour repérer les changements."
        ),
        recommendations=(
            "Utiliser des protections adaptées et les changer régulièrement. La chaleur locale et le repos "
            "peuvent soulager. Les médicaments contre la douleur doivent être utilisés selon la notice ou "
            "l'avis d'un professionnel de santé."
        ),
        alerts=(
            "Saignements très abondants avec caillots ou fatigue importante, douleurs intenses "
            "invalidantes, absence de règles inexpliquée, saignements entre les règles, après les rapports "
            "ou après la ménopause, fièvre avec douleurs pelviennes."
        ),
    ),
    _doc(
        "GYNECO_002",
        "Cancer du sein : sensibilisation et dépistage",
        CAT_GYNECO,
        ["cancer du sein", "mammographie", "dépistage", "boule dans le sein", "autopalpation", "BRCA"],
        _WHO, "https://www.who.int/news-room/fact-sheets/detail/breast-cancer",
        description=(
            "Le cancer du sein est l'un des cancers les plus fréquents chez la femme dans le monde. Détecté "
            "tôt, il offre de meilleures chances de guérison."
        ),
        essentials=(
            "La détection précoce repose sur la connaissance des symptômes et, selon l'âge et les facteurs de "
            "risque, sur le dépistage par mammographie dans le cadre de programmes organisés. L'observation "
            "de ses seins ne remplace pas le dépistage mais aide à repérer une anomalie."
        ),
        symptoms=(
            "Boule ou épaississement dans le sein ou l'aisselle, changement de taille ou de forme, "
            "rétraction du mamelon, écoulement, modification de la peau (rougeur, aspect de peau d'orange), "
            "douleur localisée persistante."
        ),
        risks=(
            "Âge, antécédents personnels ou familiaux, mutations génétiques (BRCA), obésité, alcool, "
            "sédentarité, traitement hormonal prolongé, première grossesse tardive."
        ),
        prevention=(
            "Poids sain, activité physique régulière, consommation d'alcool limitée, absence de tabac et "
            "allaitement lorsque c'est possible."
        ),
        recommendations=(
            "Se renseigner auprès de son médecin ou du programme national de dépistage sur l'âge et la "
            "fréquence de dépistage adaptés. Consulter sans attendre devant toute anomalie."
        ),
        alerts=(
            "Toute nouvelle boule, modification de la peau du sein, écoulement sanguin du mamelon ou "
            "ganglion sous l'aisselle : consultation rapide, sans attendre un dépistage programmé."
        ),
    ),
    _doc(
        "GYNECO_003",
        "Cancer du col de l'utérus, HPV et dépistage",
        CAT_GYNECO,
        ["col de l'utérus", "HPV", "papillomavirus", "frottis", "vaccination HPV", "dépistage"],
        _WHO, "https://www.who.int/news-room/fact-sheets/detail/cervical-cancer",
        description=(
            "Le cancer du col de l'utérus est dû, dans la quasi-totalité des cas, à une infection "
            "persistante par certains papillomavirus humains (HPV). C'est un cancer largement évitable."
        ),
        essentials=(
            "La vaccination contre le HPV (surtout avant le début de la vie sexuelle) et le dépistage "
            "régulier (test HPV ou frottis) permettent de prévenir ou de détecter précocement des lésions "
            "précancéreuses, avant qu'elles ne deviennent un cancer."
        ),
        symptoms=(
            "Souvent aucun au début ; plus tard : saignements après les rapports ou entre les règles, "
            "pertes inhabituelles, douleurs pelviennes."
        ),
        risks=(
            "Infection persistante par un HPV à haut risque, début précoce de la vie sexuelle, partenaires "
            "multiples, tabagisme, immunodépression (dont VIH), absence de dépistage."
        ),
        prevention=(
            "Vaccination anti-HPV selon le calendrier national, utilisation du préservatif, arrêt du tabac "
            "et dépistage régulier."
        ),
        recommendations=(
            "Discuter avec un professionnel de santé de l'âge et de la fréquence du dépistage, ainsi que "
            "des possibilités de vaccination, selon les recommandations nationales en vigueur."
        ),
        alerts=(
            "Saignements vaginaux anormaux, notamment après les rapports ou après la ménopause, pertes "
            "inhabituelles persistantes ou douleurs pelviennes durables."
        ),
    ),
    _doc(
        "GYNECO_004",
        "Grossesse : suivi prénatal et signes d'alerte",
        CAT_GYNECO,
        ["grossesse", "suivi prénatal", "consultation prénatale", "prééclampsie", "femme enceinte", "échographie"],
        _WHO, "https://www.who.int/news-room/fact-sheets/detail/maternal-mortality",
        description=(
            "Le suivi prénatal regroupe les consultations et examens réalisés pendant la grossesse pour "
            "surveiller la santé de la mère et du bébé et prévenir les complications."
        ),
        essentials=(
            "L'OMS recommande au moins huit contacts avec des professionnels de santé pendant la grossesse. "
            "Le suivi comprend la prise de tension, des analyses de sang et d'urine, des échographies, "
            "les vaccinations recommandées et des conseils nutritionnels. Une prise en charge précoce "
            "réduit les risques."
        ),
        symptoms=(
            "Signes fréquents et généralement bénins : nausées, fatigue, besoin d'uriner fréquent, seins "
            "tendus, reflux, douleurs lombaires."
        ),
        risks=(
            "Âge maternel très jeune ou avancé, hypertension, diabète, anémie, infections, tabac, alcool, "
            "grossesse multiple, antécédents obstétricaux, absence de suivi."
        ),
        prevention=(
            "Consultations régulières, alimentation variée, activité adaptée, absence de tabac et d'alcool. "
            "Ne prendre aucun médicament ni complément sans avis médical (par exemple l'acide folique est "
            "souvent conseillé par les professionnels, selon la situation)."
        ),
        recommendations=(
            "Déclarer sa grossesse tôt, préparer l'accouchement dans une structure adaptée et parler à son "
            "médecin de tout traitement en cours. Ne jamais arrêter un traitement chronique sans en discuter "
            "avec lui."
        ),
        alerts=(
            "Saignements vaginaux, perte de liquide, forte douleur abdominale, maux de tête intenses, "
            "troubles de la vue, gonflement brutal du visage ou des mains, fièvre, forte diminution des "
            "mouvements du bébé, convulsions : urgence."
        ),
    ),

    # ============================== NEUROLOGIE ============================= #
    _doc(
        "NEURO_001",
        "Accident vasculaire cérébral (AVC) : reconnaître l'urgence",
        CAT_NEURO,
        ["AVC", "accident vasculaire cérébral", "attaque cérébrale", "paralysie", "trouble de la parole", "FAST"],
        _NHS, "https://www.nhs.uk/conditions/stroke/",
        description=(
            "L'accident vasculaire cérébral est une atteinte soudaine du cerveau, due à l'obstruction d'une "
            "artère (AVC ischémique) ou à une hémorragie (AVC hémorragique). C'est une urgence médicale."
        ),
        essentials=(
            "Chaque minute compte : plus la prise en charge est rapide, plus les séquelles peuvent être "
            "limitées. Un accident ischémique transitoire (AIT), dont les signes disparaissent rapidement, "
            "est un avertissement qui nécessite aussi une évaluation urgente."
        ),
        symptoms=(
            "Test FAST : Face (visage affaissé), Arms (faiblesse d'un bras), Speech (trouble de la parole), "
            "Time (appeler les secours). Autres signes : perte de vision, vertige intense, mal de tête violent, "
            "perte d'équilibre."
        ),
        risks=(
            "Hypertension, tabac, diabète, cholestérol élevé, trouble du rythme cardiaque (fibrillation "
            "auriculaire), obésité, sédentarité, alcool excessif, âge."
        ),
        prevention=(
            "Contrôle de la tension, arrêt du tabac, alimentation saine, activité physique, suivi des "
            "maladies chroniques et des troubles du rythme cardiaque selon l'avis médical."
        ),
        recommendations=(
            "Connaître le test FAST et le partager avec son entourage. Ne pas attendre une amélioration, "
            "ne rien donner à boire ni à manger à la personne et noter l'heure de début des symptômes."
        ),
        alerts=(
            "Tout signe brutal évocateur d'un AVC, même s'il régresse : appeler immédiatement les services "
            "d'urgence."
        ),
    ),
    _doc(
        "NEURO_002",
        "La migraine et les maux de tête",
        CAT_NEURO,
        ["migraine", "céphalée", "mal de tête", "aura", "nausées", "photophobie"],
        _NHS, "https://www.nhs.uk/conditions/migraine/",
        description=(
            "La migraine est une maladie neurologique fréquente qui se manifeste par des crises de maux de "
            "tête, souvent pulsatiles et d'un seul côté, associées à d'autres symptômes."
        ),
        essentials=(
            "Les crises durent de quelques heures à quelques jours. Certaines personnes ressentent une aura "
            "(troubles visuels ou sensitifs) avant la douleur. Les déclencheurs varient : stress, manque ou "
            "excès de sommeil, jeûne, certains aliments, variations hormonales, lumière vive."
        ),
        symptoms=(
            "Douleur pulsatile, nausées, vomissements, gêne à la lumière et au bruit, aura visuelle "
            "(éclairs, taches), fatigue."
        ),
        risks=(
            "Antécédents familiaux, sexe féminin, variations hormonales, stress, troubles du sommeil."
        ),
        prevention=(
            "Horaires de sommeil et de repas réguliers, bonne hydratation, gestion du stress, carnet de "
            "suivi des crises pour repérer les déclencheurs, et éviter l'abus d'antidouleurs, qui peut "
            "entretenir les maux de tête."
        ),
        recommendations=(
            "Se reposer au calme, dans une pièce sombre. Les traitements de crise ou de fond doivent être "
            "choisis avec un médecin et utilisés selon la prescription ou la notice."
        ),
        alerts=(
            "Mal de tête brutal et violent, premier mal de tête inhabituel après 50 ans, fièvre avec "
            "raideur de la nuque, faiblesse d'un membre, trouble de la parole, confusion, convulsions ou "
            "mal de tête après un traumatisme."
        ),
    ),
    _doc(
        "NEURO_003",
        "L'épilepsie : comprendre les crises et réagir",
        CAT_NEURO,
        ["épilepsie", "crise convulsive", "convulsions", "crise d'épilepsie", "neurologie", "absence"],
        _WHO, "https://www.who.int/news-room/fact-sheets/detail/epilepsy",
        description=(
            "L'épilepsie est une maladie neurologique chronique caractérisée par des crises répétées, dues "
            "à des décharges électriques anormales dans le cerveau."
        ),
        essentials=(
            "Les crises peuvent être généralisées (perte de connaissance, convulsions) ou partielles "
            "(sensations ou mouvements anormaux, absence). Selon l'OMS, jusqu'à 70 % des personnes "
            "pourraient vivre sans crise avec un traitement adapté. La cause reste souvent inconnue."
        ),
        symptoms=(
            "Raideur puis secousses des membres, perte de connaissance, regard fixe, confusion après la "
            "crise, parfois morsure de la langue ou perte d'urine."
        ),
        risks=(
            "Traumatisme crânien, AVC, infections du cerveau, complications à la naissance, tumeurs, "
            "prédisposition génétique."
        ),
        prevention=(
            "Prévenir les traumatismes crâniens (ceinture, casque), assurer un bon suivi de la grossesse "
            "et de l'accouchement, et traiter les infections cérébrales."
        ),
        recommendations=(
            "Pendant une crise convulsive : protéger la personne des chocs, desserrer les vêtements, ne rien "
            "mettre dans sa bouche, ne pas la retenir, chronométrer la crise, puis la placer sur le côté "
            "quand les secousses cessent. Un traitement antiépileptique ne doit jamais être arrêté "
            "brutalement sans avis du médecin."
        ),
        alerts=(
            "Crise de plus de 5 minutes, crises qui se répètent sans réveil complet, première crise, "
            "blessure, difficulté à respirer après la crise, crise chez une femme enceinte ou dans l'eau."
        ),
    ),

    # ============ PNEUMOLOGIE ET MALADIES RESPIRATOIRES ==================== #
    _doc(
        "PNEUMO_001",
        "L'asthme : comprendre et contrôler la maladie",
        CAT_PNEUMO,
        ["asthme", "sifflements", "essoufflement", "inhalateur", "crise d'asthme", "bronches"],
        _WHO, "https://www.who.int/news-room/fact-sheets/detail/asthma",
        description=(
            "L'asthme est une maladie chronique des bronches : elles deviennent inflammées et se resserrent, "
            "ce qui gêne le passage de l'air."
        ),
        essentials=(
            "Il évolue par crises, souvent déclenchées par des allergènes, des infections respiratoires, "
            "l'effort, l'air froid, la fumée ou la pollution. Bien contrôlé grâce à un traitement adapté et "
            "à un plan d'action écrit, il permet une vie normale. Le diagnostic nécessite une évaluation "
            "médicale (dont la mesure du souffle ou spirométrie)."
        ),
        symptoms=(
            "Sifflements, toux (surtout la nuit), oppression thoracique, essoufflement, gêne à l'effort."
        ),
        risks=(
            "Antécédents familiaux, allergies, eczéma, tabagisme actif ou passif, pollution, moisissures, "
            "acariens, expositions professionnelles."
        ),
        prevention=(
            "Éviter les déclencheurs connus, ne pas fumer ni exposer les enfants à la fumée, aérer le "
            "logement, limiter acariens et moisissures, et se faire vacciner contre la grippe si "
            "recommandé."
        ),
        recommendations=(
            "Suivre le plan d'action établi avec son médecin, apprendre la bonne technique d'utilisation "
            "de l'inhalateur et ne pas modifier ni arrêter un traitement de fond sans avis médical."
        ),
        alerts=(
            "Difficulté à parler en phrases complètes, lèvres bleutées, respiration très rapide, absence "
            "d'amélioration avec le traitement de secours prescrit, épuisement : appeler les urgences."
        ),
    ),
    _doc(
        "PNEUMO_002",
        "BPCO : la bronchopneumopathie chronique obstructive",
        CAT_PNEUMO,
        ["BPCO", "tabagisme", "toux chronique", "bronchite chronique", "emphysème", "essoufflement"],
        _WHO, "https://www.who.int/news-room/fact-sheets/detail/chronic-obstructive-pulmonary-disease-(copd)",
        description=(
            "La BPCO est une maladie pulmonaire chronique qui rétrécit durablement les voies respiratoires "
            "et rend la respiration progressivement plus difficile."
        ),
        essentials=(
            "Le tabagisme en est la cause principale, avec l'exposition professionnelle aux poussières ou "
            "produits chimiques et à la fumée de combustibles utilisés pour cuisiner ou se chauffer. Les "
            "lésions ne sont pas totalement réversibles, mais la progression peut être ralentie. Le "
            "diagnostic repose sur la spirométrie."
        ),
        symptoms=(
            "Toux chronique avec crachats, essoufflement à l'effort, sifflements, oppression thoracique, "
            "infections respiratoires fréquentes, fatigue."
        ),
        risks=(
            "Tabagisme actif ou passif, poussières et produits chimiques professionnels, pollution de "
            "l'air intérieur, infections respiratoires répétées dans l'enfance, asthme mal contrôlé."
        ),
        prevention=(
            "Arrêt du tabac (mesure la plus efficace), bonne ventilation des lieux de cuisine ou de "
            "chauffage, protection au travail, vaccinations recommandées par le médecin."
        ),
        recommendations=(
            "Consulter en cas de toux chronique, surtout chez un fumeur ou ancien fumeur. La réhabilitation "
            "respiratoire et une activité physique adaptée aident. Ne pas interrompre un traitement inhalé "
            "prescrit sans avis."
        ),
        alerts=(
            "Essoufflement qui s'aggrave, crachats purulents ou sanglants, fièvre, lèvres bleutées, "
            "confusion, gonflement des jambes."
        ),
    ),
    _doc(
        "PNEUMO_003",
        "La tuberculose : dépistage, traitement et prévention",
        CAT_PNEUMO,
        ["tuberculose", "toux persistante", "BCG", "crachats", "infection pulmonaire", "dépistage"],
        _WHO, "https://www.who.int/news-room/fact-sheets/detail/tuberculosis",
        description=(
            "La tuberculose est une maladie infectieuse causée par la bactérie Mycobacterium tuberculosis. "
            "Elle touche le plus souvent les poumons."
        ),
        essentials=(
            "Elle se transmet par l'air lorsqu'une personne atteinte de tuberculose pulmonaire tousse. Elle "
            "est guérissable grâce à un traitement antibiotique de plusieurs mois, prescrit par un médecin "
            "et suivi sans interruption : l'arrêt prématuré favorise la résistance. Avoir été infecté "
            "ne signifie pas toujours être malade."
        ),
        symptoms=(
            "Toux persistante pendant au moins deux semaines (parfois avec du sang), fièvre, sueurs "
            "nocturnes, perte de poids, fatigue, douleur thoracique."
        ),
        risks=(
            "Contact étroit avec une personne malade, infection par le VIH, diabète, malnutrition, tabac, "
            "alcool, immunodépression, promiscuité et conditions de vie précaires."
        ),
        prevention=(
            "Dépistage et traitement précoces des malades, aération des locaux, respect des consignes "
            "d'hygiène respiratoire, vaccination BCG selon le programme national et dépistage de "
            "l'entourage d'un malade."
        ),
        recommendations=(
            "Toute toux qui dure plus de deux semaines justifie une consultation. Les programmes nationaux de "
            "lutte contre la tuberculose organisent le dépistage et la prise en charge : renseignez-vous "
            "auprès d'un centre de santé."
        ),
        alerts=(
            "Crachats de sang, essoufflement, fièvre persistante, amaigrissement marqué ou toux qui se "
            "prolonge."
        ),
    ),

    # ============================ GASTRO-ENTÉROLOGIE ======================= #
    _doc(
        "GASTRO_001",
        "Reflux gastro-œsophagien et brûlures d'estomac",
        CAT_GASTRO,
        ["reflux", "RGO", "brûlures d'estomac", "acidité", "œsophage", "hernie hiatale"],
        _NHS, "https://www.nhs.uk/conditions/heartburn-and-acid-reflux/",
        description=(
            "Le reflux gastro-œsophagien correspond à la remontée d'acide de l'estomac vers l'œsophage, ce "
            "qui provoque des brûlures derrière le sternum."
        ),
        essentials=(
            "Il survient lorsque le muscle situé entre l'estomac et l'œsophage se relâche. Fréquent et "
            "souvent bénin, il peut, s'il est chronique, irriter l'œsophage (œsophagite). Une hernie "
            "hiatale peut en être responsable."
        ),
        symptoms=(
            "Brûlures remontant derrière le sternum, régurgitations acides, goût amer dans la bouche, "
            "toux nocturne, gêne en avalant, voix enrouée."
        ),
        risks=(
            "Surpoids, grossesse, tabac, alcool, repas copieux ou tardifs, café, aliments gras ou épicés, "
            "certains médicaments, hernie hiatale."
        ),
        prevention=(
            "Prendre des repas plus légers, éviter de s'allonger dans les deux à trois heures suivant le "
            "repas, surélever la tête du lit, perdre du poids en cas de surpoids, arrêter le tabac et "
            "limiter alcool, café et aliments déclencheurs."
        ),
        recommendations=(
            "Un pharmacien peut conseiller des solutions de courte durée. Si les symptômes durent ou "
            "reviennent, consulter : ne pas poursuivre des médicaments contre l'acidité sur de longues "
            "périodes sans avis médical."
        ),
        alerts=(
            "Difficulté ou douleur en avalant, vomissements répétés ou avec du sang, selles noires, perte "
            "de poids inexpliquée, anémie, douleur thoracique (qui peut être d'origine cardiaque), "
            "symptômes persistants plus de quelques semaines."
        ),
    ),
    _doc(
        "GASTRO_002",
        "Gastro-entérite aiguë de l'adulte",
        CAT_GASTRO,
        ["gastro-entérite", "diarrhée", "vomissements", "norovirus", "intoxication alimentaire", "déshydratation"],
        _NHS, "https://www.nhs.uk/conditions/diarrhoea-and-vomiting/",
        description=(
            "La gastro-entérite aiguë est une infection du système digestif, le plus souvent virale "
            "(norovirus, rotavirus), qui provoque diarrhée et vomissements."
        ),
        essentials=(
            "Très contagieuse, elle se transmet par les mains, les aliments ou l'eau contaminés. Elle guérit "
            "habituellement en quelques jours. Le risque principal est la déshydratation, surtout chez la "
            "personne âgée, la femme enceinte et les personnes fragiles."
        ),
        symptoms=(
            "Selles liquides, nausées, vomissements, crampes abdominales, fièvre modérée, maux de tête, "
            "fatigue."
        ),
        risks=(
            "Aliments mal conservés ou insuffisamment cuits, eau non potable, mains mal lavées, voyage, vie "
            "en collectivité, fragilité."
        ),
        prevention=(
            "Se laver les mains après les toilettes et avant les repas, respecter la chaîne du froid et la "
            "cuisson des aliments, boire une eau sûre et éviter de préparer les repas des autres jusqu'à "
            "environ deux jours après la fin des symptômes."
        ),
        recommendations=(
            "Boire souvent par petites gorgées (eau, solutions de réhydratation orale), manger dès que "
            "l'appétit revient et se reposer. Demandez conseil à un pharmacien avant tout médicament ; les "
            "antibiotiques sont inutiles dans la plupart des cas."
        ),
        alerts=(
            "Signes de déshydratation (urines rares ou foncées, vertiges, bouche sèche), sang dans les "
            "selles, fièvre élevée, forte douleur abdominale, vomissements incessants, symptômes qui "
            "durent plusieurs jours ou apparition au retour d'un voyage."
        ),
    ),
    _doc(
        "GASTRO_003",
        "Syndrome de l'intestin irritable (colopathie fonctionnelle)",
        CAT_GASTRO,
        ["intestin irritable", "colopathie", "ballonnements", "constipation", "diarrhée chronique", "douleurs abdominales"],
        _NHS, "https://www.nhs.uk/conditions/irritable-bowel-syndrome-ibs/",
        description=(
            "Le syndrome de l'intestin irritable est un trouble digestif chronique et fréquent, sans lésion "
            "visible de l'intestin, qui associe douleurs abdominales et troubles du transit."
        ),
        essentials=(
            "Ses causes ne sont pas totalement élucidées (sensibilité de l'intestin, stress, alimentation, "
            "infection digestive passée). Il évolue par poussées et n'augmente pas le risque de cancer "
            "colorectal. Le diagnostic nécessite d'avoir écarté d'autres maladies."
        ),
        symptoms=(
            "Douleurs ou crampes abdominales soulagées par les selles, ballonnements, diarrhée, "
            "constipation ou alternance des deux, gaz, sensation d'évacuation incomplète."
        ),
        risks=(
            "Stress, anxiété, antécédent de gastro-entérite, aliments déclencheurs, sexe féminin, âge "
            "inférieur à 50 ans."
        ),
        prevention=(
            "Repas réguliers, mastication lente, bonne hydratation, activité physique, gestion du stress, "
            "sommeil suffisant et tenue d'un carnet alimentaire pour repérer les aliments qui gênent."
        ),
        recommendations=(
            "Adapter les fibres alimentaires au type de symptômes, limiter caféine, alcool et aliments très "
            "gras. Un régime d'exclusion doit se faire avec un diététicien ou un médecin. Consulter pour "
            "confirmer le diagnostic."
        ),
        alerts=(
            "Sang dans les selles, selles noires, perte de poids inexpliquée, fièvre, douleur nocturne, "
            "anémie, antécédents familiaux de cancer colorectal, début des symptômes après 50 ans."
        ),
    ),

    # =============== SANTÉ MENTALE ET BIEN-ÊTRE PSYCHOLOGIQUE ============== #
    _doc(
        "MENTAL_001",
        "La dépression : reconnaître et se faire aider",
        CAT_MENTAL,
        ["dépression", "tristesse", "perte d'intérêt", "moral", "santé mentale", "psychothérapie"],
        _WHO, "https://www.who.int/news-room/fact-sheets/detail/depression",
        description=(
            "La dépression est un trouble mental fréquent caractérisé par une tristesse persistante ou une "
            "perte d'intérêt ou de plaisir pendant au moins deux semaines, avec un retentissement sur la "
            "vie quotidienne."
        ),
        essentials=(
            "Ce n'est pas un signe de faiblesse et elle peut toucher toute personne, à tout âge. Elle se "
            "soigne : psychothérapie, parfois médicaments prescrits, soutien de l'entourage. Les symptômes "
            "varient d'une personne à l'autre."
        ),
        symptoms=(
            "Humeur triste, perte d'intérêt, fatigue, troubles du sommeil ou de l'appétit, difficultés de "
            "concentration, culpabilité, ralentissement, idées sombres ou pensées de mort."
        ),
        risks=(
            "Événements de vie difficiles (deuil, violences, perte d'emploi), isolement, antécédents "
            "familiaux, maladie chronique, consommation de substances, période après l'accouchement."
        ),
        prevention=(
            "Garder des liens sociaux, pratiquer une activité physique, maintenir un sommeil régulier, "
            "parler de ses difficultés, limiter alcool et drogues et demander de l'aide tôt."
        ),
        recommendations=(
            "Parler à un proche et consulter un médecin ou un psychologue. Un antidépresseur prescrit ne "
            "doit jamais être arrêté brutalement : demandez l'avis du médecin."
        ),
        alerts=(
            "Idées suicidaires ou envie de se faire du mal : demandez de l'aide immédiatement (urgences, "
            "médecin ou proche). Consulter aussi si les symptômes durent plus de deux semaines avec un "
            "impact important."
        ),
    ),
    _doc(
        "MENTAL_002",
        "Les troubles anxieux : stress, angoisse et crises de panique",
        CAT_MENTAL,
        ["anxiété", "angoisse", "crise de panique", "stress", "phobie", "trouble anxieux"],
        _WHO, "https://www.who.int/news-room/fact-sheets/detail/anxiety-disorders",
        description=(
            "Les troubles anxieux se caractérisent par une peur ou une inquiétude excessives, persistantes "
            "et difficiles à contrôler, qui dépassent la réaction normale face au stress."
        ),
        essentials=(
            "Ils regroupent l'anxiété généralisée, le trouble panique, les phobies et l'anxiété sociale. "
            "Ils se traitent bien, notamment par des psychothérapies comme la thérapie "
            "cognitivo-comportementale, et parfois par des médicaments prescrits. L'anxiété occasionnelle est "
            "normale ; elle devient un trouble lorsqu'elle envahit la vie quotidienne."
        ),
        symptoms=(
            "Inquiétudes constantes, tension musculaire, palpitations, oppression, souffle court, "
            "tremblements, sueurs, troubles du sommeil, irritabilité, évitement de certaines situations."
        ),
        risks=(
            "Stress prolongé, traumatismes, antécédents familiaux, tempérament anxieux, excès de caféine, "
            "alcool ou autres substances, maladies chroniques."
        ),
        prevention=(
            "Activité physique, respiration lente, relaxation, sommeil suffisant, limitation de la caféine "
            "et de l'alcool, maintien des liens sociaux et apprentissage de la gestion du stress."
        ),
        recommendations=(
            "Éviter de fuir systématiquement les situations qui font peur et consulter si l'anxiété gêne le "
            "travail, les relations ou le sommeil. Les médicaments anxiolytiques ne se prennent que sur "
            "prescription et ne s'arrêtent pas brutalement."
        ),
        alerts=(
            "Douleur thoracique ou difficulté à respirer (une cause physique doit être écartée en urgence), "
            "idées suicidaires, anxiété invalidante ou usage d'alcool ou de médicaments pour calmer l'anxiété."
        ),
    ),
    _doc(
        "MENTAL_003",
        "Détresse psychologique et prévention du suicide",
        CAT_MENTAL,
        ["suicide", "idées suicidaires", "détresse psychologique", "prévention du suicide", "soutien", "crise"],
        _WHO, "https://www.who.int/news-room/fact-sheets/detail/suicide",
        description=(
            "Les pensées suicidaires traduisent une grande souffrance psychique. Elles ne sont ni un caprice "
            "ni une fatalité : des aides existent et la prévention est possible."
        ),
        essentials=(
            "Selon l'OMS, le suicide est un problème majeur de santé publique qui peut être prévenu. Parler "
            "du suicide avec une personne en détresse ne provoque pas le passage à l'acte et peut au "
            "contraire la soulager. Le risque augmente en cas de dépression, de consommation de substances, "
            "d'isolement, de violences ou de deuil."
        ),
        symptoms=(
            "Signes d'alerte chez un proche : propos sur la mort ou sur le fait d'être un fardeau, "
            "isolement, changement brutal de comportement, désespoir, abus de substances, don d'objets "
            "personnels."
        ),
        risks=(
            "Antécédent de tentative, trouble mental, abus de substances, douleur chronique, événements de "
            "vie douloureux, isolement, discrimination, accès à des moyens dangereux."
        ),
        prevention=(
            "Repérage précoce, soutien de l'entourage, accès aux soins de santé mentale, limitation de "
            "l'accès aux moyens dangereux et maintien du lien social."
        ),
        recommendations=(
            "Écouter sans juger, poser la question directement avec bienveillance, ne pas laisser seule une "
            "personne en danger immédiat, éloigner les moyens dangereux et l'aider à joindre un "
            "professionnel ou les urgences."
        ),
        alerts=(
            "Danger immédiat (projet précis, moyens à disposition, tentative en cours) : appeler les "
            "urgences sans attendre. Si vous êtes vous-même concerné, parlez-en dès maintenant à un proche, "
            "à un médecin ou aux urgences."
        ),
    ),

    # ===================== NUTRITION ET HYGIÈNE DE VIE ===================== #
    _doc(
        "NUTRI_001",
        "Les bases d'une alimentation saine",
        CAT_NUTRI,
        ["alimentation saine", "fruits et légumes", "sel", "sucre", "graisses", "nutrition"],
        _WHO, "https://www.who.int/news-room/fact-sheets/detail/healthy-diet",
        description=(
            "Une alimentation saine protège contre la malnutrition sous toutes ses formes et contre des "
            "maladies comme le diabète, les maladies cardiovasculaires et certains cancers."
        ),
        essentials=(
            "Repères de l'OMS pour l'adulte : au moins 400 g de fruits et légumes par jour (hors pommes de "
            "terre et tubercules), moins de 10 % de l'apport énergétique provenant des sucres libres, moins "
            "de 30 % provenant des graisses (en privilégiant les graisses insaturées) et moins de 5 g de "
            "sel par jour. Ce sont des repères généraux, non personnalisés."
        ),
        symptoms=(
            "Signes possibles d'une alimentation déséquilibrée : fatigue, prise ou perte de poids, "
            "carences (par exemple anémie), constipation, caries."
        ),
        risks=(
            "Aliments ultra-transformés, boissons sucrées, excès de sel, graisses saturées, faible apport "
            "en fibres, repas sautés."
        ),
        prevention=(
            "Cuisiner à la maison, choisir des céréales complètes, des légumineuses et des fruits secs non "
            "salés, boire de l'eau en priorité et limiter les produits sucrés, salés et frits."
        ),
        recommendations=(
            "Varier les aliments, lire les étiquettes et adapter son alimentation à son âge, une "
            "grossesse ou une maladie avec l'aide d'un diététicien ou d'un médecin pour tout régime "
            "spécifique."
        ),
        alerts=(
            "Perte de poids involontaire, appétit très diminué, fatigue persistante, régime restrictif "
            "extrême ou comportements alimentaires inquiétants (troubles des conduites alimentaires)."
        ),
    ),
    _doc(
        "NUTRI_002",
        "Activité physique : bienfaits et repères généraux",
        CAT_NUTRI,
        ["activité physique", "sédentarité", "sport", "marche", "exercice", "condition physique"],
        _WHO, "https://www.who.int/news-room/fact-sheets/detail/physical-activity",
        description=(
            "L'activité physique régulière améliore la santé du cœur, des muscles et des os, l'humeur et le "
            "sommeil, et réduit le risque de nombreuses maladies chroniques."
        ),
        essentials=(
            "Pour les adultes de 18 à 64 ans, l'OMS recommande 150 à 300 minutes par semaine d'activité "
            "aérobie d'intensité modérée (ou 75 à 150 minutes d'intensité soutenue), ainsi que des exercices "
            "de renforcement musculaire au moins deux jours par semaine. Chez les enfants et adolescents : "
            "en moyenne 60 minutes par jour d'intensité modérée à soutenue."
        ),
        symptoms=(
            "Signes de sédentarité prolongée : essoufflement rapide, fatigue précoce, raideurs, prise de "
            "poids."
        ),
        risks=(
            "Position assise prolongée, temps d'écran, déplacements motorisés, environnement peu sûr, "
            "douleurs chroniques."
        ),
        prevention=(
            "Marcher, prendre les escaliers, faire du vélo, pratiquer un sport collectif et interrompre "
            "régulièrement les périodes assises."
        ),
        recommendations=(
            "Commencer progressivement, choisir une activité agréable, s'hydrater et s'échauffer. En cas de "
            "maladie chronique, de grossesse ou d'âge avancé, demander l'avis d'un médecin pour adapter "
            "l'activité. Toute activité vaut mieux que l'inactivité."
        ),
        alerts=(
            "Douleur thoracique, malaise, essoufflement anormal, palpitations, vertiges ou douleur "
            "articulaire persistante pendant l'effort : arrêter et consulter."
        ),
    ),
    _doc(
        "NUTRI_003",
        "Surpoids et obésité : repères et prévention",
        CAT_NUTRI,
        ["obésité", "surpoids", "IMC", "indice de masse corporelle", "tour de taille", "poids"],
        _WHO, "https://www.who.int/news-room/fact-sheets/detail/obesity-and-overweight",
        description=(
            "Le surpoids et l'obésité correspondent à une accumulation anormale ou excessive de graisse "
            "corporelle pouvant nuire à la santé."
        ),
        essentials=(
            "Chez l'adulte, l'indice de masse corporelle (IMC = poids en kg divisé par la taille en mètres "
            "au carré) sert de repère : un IMC de 25 ou plus indique un surpoids, de 30 ou plus une "
            "obésité. L'IMC est un indicateur imparfait, qui ne tient pas compte de la masse musculaire ni "
            "de la répartition de la graisse ; le tour de taille complète l'évaluation. Chez l'enfant, on "
            "utilise des courbes de croissance."
        ),
        symptoms=(
            "Essoufflement, ronflements, douleurs articulaires, fatigue, transpiration importante."
        ),
        risks=(
            "Alimentation trop calorique, sédentarité, prédisposition génétique, manque de sommeil, stress, "
            "certains médicaments ou maladies hormonales."
        ),
        prevention=(
            "Alimentation équilibrée, activité physique régulière, sommeil suffisant, limitation des "
            "boissons sucrées et du grignotage, et allaitement des nourrissons."
        ),
        recommendations=(
            "Viser des objectifs progressifs et durables avec le soutien d'un professionnel de santé, et "
            "éviter les régimes « miracles » et les produits amaigrissants non validés."
        ),
        alerts=(
            "Prise de poids rapide, essoufflement au repos, pauses respiratoires pendant le sommeil, "
            "douleurs thoraciques, soif intense, gonflement des jambes ou détresse psychologique."
        ),
    ),
    _doc(
        "NUTRI_004",
        "Sommeil et insomnie : hygiène du sommeil",
        CAT_NUTRI,
        ["sommeil", "insomnie", "hygiène du sommeil", "fatigue", "réveils nocturnes", "apnée du sommeil"],
        _NHS, "https://www.nhs.uk/conditions/insomnia/",
        description=(
            "Le sommeil est essentiel à la récupération physique, à la mémoire et à l'équilibre émotionnel. "
            "L'insomnie se caractérise par des difficultés à s'endormir, à rester endormi ou des réveils "
            "trop précoces, avec un retentissement en journée."
        ),
        essentials=(
            "Les besoins varient selon l'âge ; la plupart des adultes dorment environ 7 à 9 heures par "
            "nuit. L'insomnie peut être passagère (stress, voyage) ou chronique, lorsqu'elle persiste "
            "plusieurs mois."
        ),
        symptoms=(
            "Fatigue, somnolence, irritabilité, troubles de la concentration, maux de tête, baisse des "
            "performances et humeur instable."
        ),
        risks=(
            "Stress, anxiété, dépression, caféine, alcool, écrans le soir, horaires irréguliers, douleurs, "
            "apnée du sommeil, certains médicaments."
        ),
        prevention=(
            "Horaires réguliers, chambre calme, sombre et fraîche, pas de caféine l'après-midi ni d'écrans "
            "juste avant le coucher, activité physique en journée, repas légers et pas d'alcool le soir."
        ),
        recommendations=(
            "Instaurer un rituel de détente et ne pas rester éveillé trop longtemps au lit. Les somnifères "
            "ne se prennent que sur avis médical et ne s'arrêtent pas brutalement sans conseil."
        ),
        alerts=(
            "Ronflements forts avec pauses respiratoires, somnolence dangereuse en conduisant, insomnie qui "
            "dure plusieurs semaines, idées sombres ou mouvements anormaux pendant le sommeil."
        ),
    ),

    # ======================= PRÉVENTION ET VACCINATION ===================== #
    _doc(
        "PREV_001",
        "La vaccination : principes, bénéfices et sécurité",
        CAT_PREV,
        ["vaccination", "vaccin", "immunité collective", "calendrier vaccinal", "rappel", "immunisation"],
        _WHO, "https://www.who.int/news-room/fact-sheets/detail/immunization-coverage",
        description=(
            "La vaccination entraîne le système immunitaire à reconnaître et combattre certains microbes "
            "avant la maladie. Elle protège la personne vaccinée et, grâce à l'immunité collective, son "
            "entourage."
        ),
        essentials=(
            "Les vaccins préviennent de nombreuses maladies graves (rougeole, polio, diphtérie, tétanos, "
            "coqueluche, hépatite B, etc.). Selon l'OMS, la vaccination évite chaque année plusieurs millions "
            "de décès. Le calendrier vaccinal est défini par chaque pays : au Maroc, il relève du ministère de "
            "la Santé et doit être consulté auprès des autorités ou d'un professionnel de santé. Les effets "
            "indésirables courants sont généralement légers ; les réactions graves sont très rares."
        ),
        symptoms=(
            "Après une vaccination : douleur ou rougeur au point d'injection, fatigue, fièvre modérée "
            "pendant un à deux jours."
        ),
        risks=(
            "Personnes plus exposées aux complications des maladies évitables par la vaccination : "
            "nourrissons, femmes enceintes, personnes âgées, malades chroniques, personnes immunodéprimées, "
            "soignants, voyageurs."
        ),
        prevention=(
            "Respecter le calendrier vaccinal, rattraper les doses manquantes, faire les rappels "
            "recommandés et se renseigner sur les vaccins du voyageur."
        ),
        recommendations=(
            "Conserver le carnet de santé ou de vaccination, demander à un professionnel quels vaccins sont "
            "recommandés selon l'âge et la situation, et signaler allergies ou réactions antérieures."
        ),
        alerts=(
            "Gonflement du visage ou de la gorge, difficulté à respirer, urticaire généralisée ou malaise "
            "après une vaccination : urgence. Fièvre élevée persistante ou convulsions : consulter."
        ),
        note=(
            "Le calendrier vaccinal marocain n'est pas détaillé ici faute de source vérifiée dans ce "
            "document. Consulter https://www.sante.gov.ma/ pour le calendrier national à jour."
        ),
    ),
    _doc(
        "PREV_002",
        "Grippe saisonnière : prévention et gestes barrières",
        CAT_PREV,
        ["grippe", "influenza", "vaccin antigrippal", "gestes barrières", "hygiène des mains", "épidémie"],
        _WHO, "https://www.who.int/news-room/fact-sheets/detail/influenza-(seasonal)",
        description=(
            "La grippe saisonnière est une infection respiratoire aiguë contagieuse due aux virus influenza. "
            "Elle survient par épidémies, surtout pendant la saison froide."
        ),
        essentials=(
            "Elle se distingue du rhume par un début brutal et une forte fièvre. La plupart des personnes "
            "guérissent en une à deux semaines, mais elle peut être grave chez les personnes à risque. La "
            "vaccination annuelle est le moyen de prévention le plus efficace, car les virus évoluent "
            "d'une année à l'autre."
        ),
        symptoms=(
            "Fièvre, frissons, toux sèche, mal de gorge, courbatures, maux de tête, grande fatigue, nez qui "
            "coule."
        ),
        risks=(
            "Jeunes enfants, personnes âgées, femmes enceintes, maladies chroniques (cœur, poumons, "
            "diabète), immunodépression, vie en collectivité, métiers de santé."
        ),
        prevention=(
            "Vaccination annuelle, lavage fréquent des mains, tousser dans son coude, mouchoirs à usage "
            "unique, aération des pièces, masque en présence de personnes fragiles lorsque l'on est "
            "malade et repos à domicile."
        ),
        recommendations=(
            "Se reposer, boire suffisamment et éviter les contacts avec les personnes fragiles. Les "
            "antiviraux ne s'utilisent que sur prescription ; les antibiotiques sont inefficaces contre le "
            "virus de la grippe."
        ),
        alerts=(
            "Difficulté à respirer, douleur thoracique, confusion, somnolence importante, fièvre qui "
            "dure plusieurs jours ou réapparaît après amélioration, déshydratation, aggravation d'une "
            "maladie chronique."
        ),
    ),
    _doc(
        "PREV_003",
        "Tabac : risques pour la santé et aide à l'arrêt",
        CAT_PREV,
        ["tabac", "tabagisme", "arrêt du tabac", "sevrage", "nicotine", "cigarette", "chicha"],
        _WHO, "https://www.who.int/news-room/fact-sheets/detail/tobacco",
        description=(
            "Le tabagisme est l'une des principales causes évitables de maladie et de décès dans le monde. "
            "La fumée de tabac contient des milliers de substances toxiques, dont plusieurs cancérigènes."
        ),
        essentials=(
            "Il augmente le risque de cancers (poumon, bouche, gorge, vessie), de maladies cardiovasculaires, "
            "de BPCO et de complications de la grossesse. Le tabagisme passif est également nocif. La "
            "nicotine entraîne une forte dépendance, mais arrêter est bénéfique à tout âge."
        ),
        symptoms=(
            "Toux chronique, essoufflement, infections respiratoires fréquentes, fatigue. Lors du sevrage : "
            "envies de fumer, irritabilité, nervosité, troubles du sommeil."
        ),
        risks=(
            "Début précoce, entourage fumeur, stress, dépendance. Le narguilé (chicha), le tabac à "
            "mâcher et les cigarettes électroniques comportent aussi des risques pour la santé."
        ),
        prevention=(
            "Ne pas commencer, protéger les enfants de la fumée et privilégier des lieux sans tabac."
        ),
        recommendations=(
            "Fixer une date d'arrêt, demander l'aide d'un professionnel (médecin, pharmacien, tabacologue) "
            "et s'appuyer sur son entourage. Les substituts nicotiniques et autres aides médicamenteuses "
            "s'utilisent avec les conseils d'un professionnel, sans automédication."
        ),
        alerts=(
            "Toux de plus de trois semaines, crachats sanglants, enrouement persistant, douleur "
            "thoracique, perte de poids inexpliquée ou essoufflement croissant."
        ),
    ),

    # =============== PREMIERS SECOURS ET SITUATIONS D'URGENCE ============== #
    _doc(
        "URGENCE_001",
        "Arrêt cardiaque : massage cardiaque et défibrillateur",
        CAT_URGENCE,
        ["arrêt cardiaque", "massage cardiaque", "RCR", "réanimation", "défibrillateur", "DAE", "inconscient"],
        _NHS, "https://www.nhs.uk/conditions/first-aid/cpr/",
        description=(
            "L'arrêt cardiaque est l'arrêt brutal et inattendu de l'activité efficace du cœur : la personne "
            "perd connaissance, ne répond pas et ne respire pas normalement. Seule une action immédiate "
            "peut lui laisser une chance de survie."
        ),
        essentials=(
            "Le massage cardiaque (compressions thoraciques) maintient la circulation du sang vers le "
            "cerveau en attendant les secours et un défibrillateur automatisé externe (DAE). Même sans "
            "formation, des compressions continues valent mieux que l'absence d'action. Une formation aux "
            "gestes de premiers secours est vivement recommandée."
        ),
        symptoms=(
            "Personne inconsciente qui ne répond pas, ne respire pas ou présente une respiration anormale "
            "(halètements)."
        ),
        risks=(
            "Maladie cardiaque, infarctus, troubles du rythme, noyade, électrocution, intoxication, "
            "traumatisme grave."
        ),
        prevention=(
            "Prévention cardiovasculaire, formation aux gestes qui sauvent et repérage des défibrillateurs "
            "dans les lieux fréquentés."
        ),
        recommendations=(
            "1) Sécuriser les lieux. 2) Vérifier si la personne répond et respire. 3) Appeler les secours "
            "ou demander à quelqu'un de le faire et chercher un défibrillateur. 4) Sans respiration "
            "normale, commencer les compressions au centre de la poitrine, bras tendus, à un rythme "
            "d'environ 100 à 120 par minute, en enfonçant le thorax d'environ 5 à 6 cm chez l'adulte. "
            "5) Utiliser le défibrillateur dès qu'il est disponible en suivant ses instructions vocales et "
            "continuer jusqu'à l'arrivée des secours."
        ),
        alerts=(
            "Toute personne inconsciente sans respiration normale : appeler immédiatement les secours. Les "
            "gestes pour les enfants et les nourrissons diffèrent : se référer à une formation."
        ),
    ),
    _doc(
        "URGENCE_002",
        "Étouffement : obstruction des voies aériennes par un corps étranger",
        CAT_URGENCE,
        ["étouffement", "fausse route", "Heimlich", "obstruction", "corps étranger", "suffocation"],
        _NHS, "https://www.nhs.uk/conditions/first-aid/choking/",
        description=(
            "L'étouffement survient lorsqu'un aliment ou un objet bloque le passage de l'air dans la gorge "
            "ou la trachée."
        ),
        essentials=(
            "On distingue l'obstruction partielle (la personne peut tousser, respirer, parler) de "
            "l'obstruction totale (elle ne peut ni parler, ni respirer, ni tousser efficacement). Le danger "
            "est l'asphyxie en quelques minutes."
        ),
        symptoms=(
            "Mains portées à la gorge, impossibilité de parler, toux faible ou absente, respiration "
            "bruyante ou nulle, visage rouge puis bleuté, perte de connaissance."
        ),
        risks=(
            "Manger trop vite, parler en mangeant, aliments durs ou ronds, petits objets chez le jeune "
            "enfant, troubles de la déglutition, alcool."
        ),
        prevention=(
            "Mâcher lentement, couper les aliments en petits morceaux pour les jeunes enfants, tenir les "
            "petits objets hors de leur portée et surveiller les repas des enfants et des personnes ayant "
            "des troubles de la déglutition."
        ),
        recommendations=(
            "Chez l'adulte ou l'enfant conscient avec obstruction sévère : encourager à tousser ; si "
            "c'est inefficace, donner jusqu'à 5 claques vigoureuses dans le dos entre les omoplates ; puis, "
            "si besoin, jusqu'à 5 compressions abdominales (manœuvre de Heimlich), en alternant, et appeler "
            "les secours si cela échoue. Les gestes pour les nourrissons et les femmes enceintes diffèrent : "
            "se référer à une formation. Si la personne perd connaissance, commencer la réanimation."
        ),
        alerts=(
            "Tout étouffement qui ne cède pas immédiatement, toute perte de connaissance, et toute personne "
            "ayant reçu des compressions abdominales doivent être évalués médicalement."
        ),
    ),
    _doc(
        "URGENCE_003",
        "Brûlures et ébouillantements : premiers gestes",
        CAT_URGENCE,
        ["brûlure", "ébouillantement", "cloques", "eau froide", "brûlure chimique", "premiers secours"],
        _NHS, "https://www.nhs.uk/conditions/burns-and-scalds/",
        description=(
            "Les brûlures sont des lésions de la peau et des tissus causées par la chaleur, des produits "
            "chimiques, l'électricité ou le frottement. Les ébouillantements par liquides chauds sont "
            "fréquents chez le jeune enfant."
        ),
        essentials=(
            "La gravité dépend de la profondeur, de l'étendue, de la localisation (visage, mains, organes "
            "génitaux, articulations) et de l'âge. Refroidir rapidement la brûlure limite les dégâts."
        ),
        symptoms=(
            "Rougeur, douleur, gonflement, cloques ; brûlure profonde : peau blanche, brune ou noirâtre, "
            "parfois peu douloureuse car les nerfs sont atteints."
        ),
        risks=(
            "Cuisine, liquides chauds, feu, électricité, produits chimiques, soleil, jeunes enfants, "
            "personnes âgées."
        ),
        prevention=(
            "Tourner les manches des casseroles vers l'intérieur, vérifier la température de l'eau du bain, "
            "éloigner les enfants de la cuisine et des fers à repasser, installer des détecteurs de fumée "
            "et protéger les prises électriques."
        ),
        recommendations=(
            "Éloigner la personne de la source, refroidir immédiatement à l'eau courante fraîche (non "
            "glacée) pendant 20 minutes, retirer les vêtements et bijoux non collés à la peau, puis couvrir "
            "avec un film alimentaire propre ou un linge propre non pelucheux. Ne pas appliquer de glace, "
            "beurre, dentifrice ni autre remède, et ne pas percer les cloques."
        ),
        alerts=(
            "Brûlure plus grande que la paume de la victime, profonde, au visage, aux mains, aux pieds, aux "
            "organes génitaux ou sur une articulation ; brûlure chimique ou électrique ; enfant ou "
            "nourrisson ; fumées inhalées ; signes d'infection."
        ),
    ),
    _doc(
        "URGENCE_004",
        "Reconnaître une urgence vitale et alerter les secours",
        CAT_URGENCE,
        ["urgence", "numéros d'urgence", "SAMU", "protection civile", "appeler les secours", "Maroc", "alerte"],
        _MOH_MA, "https://www.sante.gov.ma/",
        description=(
            "Savoir reconnaître une urgence vitale et alerter rapidement les secours peut sauver une vie. En "
            "cas de doute sur la gravité d'une situation, il vaut mieux appeler."
        ),
        essentials=(
            "Les numéros d'urgence peuvent varier selon le service et la zone géographique. Pour éviter "
            "de diffuser un numéro erroné, cette fiche ne fixe aucun numéro : utilisez uniquement les "
            "coordonnées d'urgence officiellement confirmées et mises à jour pour le pays et la région "
            "concernés. Lors de l'appel, indiquez le lieu précis, la nature du problème, le nombre de "
            "personnes concernées et leur état, donnez un numéro de rappel et suivez les instructions "
            "de l'opérateur."
        ),
        symptoms=(
            "Situations d'urgence : perte de connaissance, difficulté à respirer, douleur thoracique, signes "
            "d'AVC, hémorragie abondante, convulsions prolongées, brûlure grave, réaction allergique sévère "
            "(gonflement du visage, gêne respiratoire), traumatisme grave, intoxication, accouchement imminent."
        ),
        risks=(
            "Retard d'appel, attente d'une amélioration spontanée, absence de formation aux premiers "
            "secours, transport d'un patient grave par ses propres moyens sans avis."
        ),
        prevention=(
            "Apprendre les gestes de premiers secours, garder une trousse de secours, afficher les numéros "
            "utiles, connaître son adresse précise et conserver la liste des médicaments de la famille."
        ),
        recommendations=(
            "Sécuriser la zone, ne pas déplacer un blessé grave sauf danger immédiat, rester auprès de la "
            "personne, la rassurer et suivre les instructions de la régulation médicale. Ne rien donner à "
            "boire ni à manger à une personne en détresse."
        ),
        alerts=(
            "Dans toute situation où la vie d'une personne semble menacée : appeler sans attendre les "
            "services d'urgence."
        ),
        note=(
            "Les numéros d'urgence marocains ne sont pas affichés dans cette fiche tant qu'ils ne sont pas "
            "confirmés par une source officielle récente et spécifique. L'URL institutionnelle générale "
            "ne suffit pas à valider un numéro. Ajouter les coordonnées locales après vérification auprès "
            "des autorités compétentes."
        ),
    ),

    # ======================== SANTÉ DES PERSONNES ÂGÉES ==================== #
    _doc(
        "SENIOR_001",
        "Prévention des chutes chez la personne âgée",
        CAT_SENIOR,
        ["chutes", "personnes âgées", "équilibre", "fracture", "ostéoporose", "sécurité à domicile"],
        _WHO, "https://www.who.int/news-room/fact-sheets/detail/falls",
        description=(
            "Selon l'OMS, les chutes sont l'une des principales causes de décès par traumatisme "
            "involontaire dans le monde, et les personnes âgées sont les plus exposées aux chutes graves."
        ),
        essentials=(
            "Une chute n'est pas une conséquence inévitable du vieillissement : beaucoup peuvent être "
            "évitées. Elle peut entraîner fractures (hanche, poignet), traumatisme crânien, perte de "
            "confiance et de mobilité."
        ),
        symptoms=(
            "Signes de risque : vertiges, instabilité, peur de tomber, marche plus lente, faiblesse "
            "musculaire, baisse de la vue."
        ),
        risks=(
            "Âge, faiblesse musculaire, troubles de l'équilibre ou de la vue, maladies chroniques, "
            "certains médicaments (sédatifs, nombreux traitements simultanés), ostéoporose, logement "
            "dangereux (tapis, escaliers, mauvais éclairage), chaussures inadaptées."
        ),
        prevention=(
            "Activité physique incluant équilibre et renforcement musculaire, revue régulière des "
            "médicaments avec le médecin, contrôle de la vue, sécurisation du domicile (éclairage, barres "
            "d'appui, sols antidérapants) et chaussures fermées et stables."
        ),
        recommendations=(
            "Se lever lentement, utiliser une aide technique à la marche si elle est recommandée, et "
            "demander à son médecin si un apport en calcium et en vitamine D est utile. Parler au médecin "
            "de toute chute, même sans blessure."
        ),
        alerts=(
            "Douleur intense après une chute, impossibilité de se relever ou de bouger un membre, coup à "
            "la tête (surtout sous anticoagulants), confusion, chutes répétées ou perte de connaissance."
        ),
    ),
    _doc(
        "SENIOR_002",
        "Démence et troubles de la mémoire",
        CAT_SENIOR,
        ["démence", "Alzheimer", "mémoire", "troubles cognitifs", "désorientation", "aidants"],
        _WHO, "https://www.who.int/news-room/fact-sheets/detail/dementia",
        description=(
            "La démence est un syndrome qui altère progressivement la mémoire, le raisonnement, le "
            "comportement et l'autonomie, au-delà du vieillissement normal. La maladie d'Alzheimer en est "
            "la cause la plus fréquente."
        ),
        essentials=(
            "Ce n'est pas une conséquence normale du vieillissement. Les troubles s'aggravent "
            "progressivement. Il n'existe pas à ce jour de traitement qui guérisse la démence, mais un "
            "diagnostic précoce, un accompagnement adapté et le soutien des aidants améliorent la qualité "
            "de vie. Certains troubles de la mémoire ont des causes curables (carences, dépression, effets "
            "de médicaments, troubles thyroïdiens)."
        ),
        symptoms=(
            "Oublis répétés d'événements récents, difficulté à trouver ses mots, désorientation, "
            "difficultés dans les tâches familières, changements d'humeur ou de personnalité, perte "
            "d'initiative, objets égarés."
        ),
        risks=(
            "Âge, hypertension, diabète, tabac, alcool excessif, obésité, sédentarité, dépression, "
            "isolement social, perte d'audition non corrigée, traumatismes crâniens."
        ),
        prevention=(
            "Activité physique, alimentation saine, absence de tabac, alcool limité, contrôle de la "
            "tension, du diabète et du cholestérol, liens sociaux, activités stimulantes et correction des "
            "troubles de l'audition."
        ),
        recommendations=(
            "Consulter un médecin si des oublis perturbent la vie quotidienne. Pour l'entourage : garder des "
            "routines, sécuriser l'environnement, rester patient et demander du soutien pour les aidants."
        ),
        alerts=(
            "Perte de mémoire ou confusion brutale (urgence), errance ou disparition, agressivité, refus "
            "de manger ou de boire, chutes, épuisement de l'aidant."
        ),
    ),
    _doc(
        "SENIOR_003",
        "Vieillir en bonne santé : médicaments, nutrition et autonomie",
        CAT_SENIOR,
        ["vieillissement", "polymédication", "autonomie", "dénutrition", "personnes âgées", "médicaments"],
        _WHO, "https://www.who.int/news-room/fact-sheets/detail/ageing-and-health",
        description=(
            "Vieillir en bonne santé, c'est préserver le plus longtemps possible ses capacités physiques et "
            "mentales, son autonomie et ses liens sociaux. L'OMS insiste sur le maintien de ces capacités "
            "tout au long de la vie."
        ),
        essentials=(
            "Avec l'âge, le risque de maladies chroniques multiples augmente et la personne prend souvent "
            "plusieurs médicaments (polymédication), ce qui expose à des interactions et effets "
            "indésirables (somnolence, chutes, confusion). Elle est aussi plus vulnérable à la "
            "déshydratation, à la dénutrition, à la chaleur et au froid."
        ),
        symptoms=(
            "Signes pouvant révéler un problème : perte d'appétit ou de poids, fatigue, confusion "
            "nouvelle, chutes, somnolence, incontinence récente, isolement, tristesse, perte d'autonomie."
        ),
        risks=(
            "Polymédication, isolement, précarité, dénutrition, sédentarité, troubles de la vue ou de "
            "l'audition, maladies chroniques, deuil."
        ),
        prevention=(
            "Activité physique régulière, alimentation suffisante en protéines, bonne hydratation, "
            "vaccinations recommandées par le médecin, dépistage de la vue et de l'audition, vie sociale "
            "active et bilans de santé réguliers."
        ),
        recommendations=(
            "Tenir à jour la liste de ses médicaments et l'apporter à chaque consultation, utiliser un "
            "pilulier et demander une revue de ses traitements. Ne jamais arrêter ni modifier un "
            "traitement prescrit sans l'avis du médecin ou du pharmacien. Les proches doivent rester "
            "attentifs aux changements."
        ),
        alerts=(
            "Confusion brutale, chute, fièvre, déshydratation, perte de poids rapide, douleur thoracique, "
            "difficulté à respirer, détresse psychologique ou signes d'AVC."
        ),
    ),
]


# --------------------------------------------------------------------------- #
# Utilitaires internes
# --------------------------------------------------------------------------- #

def _normalize(text: str) -> str:
    """Normalise un texte pour la comparaison (minuscules, sans accents)."""
    decomposed = unicodedata.normalize("NFKD", text.strip().casefold())
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch))


def _clone(document: MedicalDocument) -> MedicalDocument:
    """Retourne une copie profonde d'une fiche (évite les mutations accidentelles)."""
    return copy.deepcopy(document)


# --------------------------------------------------------------------------- #
# API publique
# --------------------------------------------------------------------------- #

def get_all_documents() -> list[MedicalDocument]:
    """Retourne une copie de toutes les fiches de la base de connaissances.

    Returns:
        Liste de fiches (dictionnaires conformes à :class:`MedicalDocument`).
    """
    return [_clone(doc) for doc in MEDICAL_KNOWLEDGE_BASE]


def get_documents_by_category(category: str) -> list[MedicalDocument]:
    """Retourne les fiches d'une catégorie donnée.

    La comparaison ignore la casse et les accents.

    Args:
        category: Nom de la catégorie (voir :func:`get_categories`).

    Returns:
        Liste de fiches ; liste vide si la catégorie est inconnue.
    """
    wanted = _normalize(category)
    return [_clone(d) for d in MEDICAL_KNOWLEDGE_BASE if _normalize(d["category"]) == wanted]


def search_documents_by_keyword(
    keyword: str, *, search_in_content: bool = False
) -> list[MedicalDocument]:
    """Recherche des fiches par mot-clé (insensible à la casse et aux accents).

    La recherche porte par défaut sur les mots-clés et le titre. Il s'agit d'une
    recherche lexicale simple, complémentaire de la recherche sémantique ChromaDB.

    Args:
        keyword: Mot ou expression recherchée.
        search_in_content: Si ``True``, étend la recherche au texte des fiches.

    Returns:
        Liste de fiches correspondantes ; liste vide si ``keyword`` est vide ou sans résultat.
    """
    needle = _normalize(keyword)
    if not needle:
        return []
    results: list[MedicalDocument] = []
    for doc in MEDICAL_KNOWLEDGE_BASE:
        haystacks = [_normalize(k) for k in doc["keywords"]] + [_normalize(doc["title"])]
        if search_in_content:
            haystacks.append(_normalize(doc["content"]))
        if any(needle in h for h in haystacks):
            results.append(_clone(doc))
    return results


def get_document_by_id(document_id: str) -> MedicalDocument | None:
    """Retourne la fiche correspondant à un identifiant.

    Args:
        document_id: Identifiant unique (ex. ``"CARDIO_001"``), insensible à la casse.

    Returns:
        La fiche, ou ``None`` si l'identifiant est inconnu.
    """
    wanted = document_id.strip().upper()
    for doc in MEDICAL_KNOWLEDGE_BASE:
        if doc["id"].upper() == wanted:
            return _clone(doc)
    return None


def get_categories() -> list[str]:
    """Retourne la liste des catégories présentes, dans l'ordre canonique du projet."""
    present = {doc["category"] for doc in MEDICAL_KNOWLEDGE_BASE}
    return [c for c in CATEGORIES if c in present]


def get_chunks(
    document: MedicalDocument, *, include_disclaimer: bool = False
) -> list[dict[str, Any]]:
    """Découpe une fiche en chunks logiques (une section = un chunk).

    Chaque chunk est préfixé par le titre de la fiche afin de rester compréhensible
    isolément. Le paragraphe d'avertissement est exclu par défaut (il doit être
    ajouté une fois dans le prompt système de MediBot plutôt que dans chaque chunk).

    Args:
        document: Fiche à découper.
        include_disclaimer: Inclure la section « Avertissement » si ``True``.

    Returns:
        Liste de dictionnaires ``{"chunk_id", "text", "section", "index"}``.
    """
    chunks: list[dict[str, Any]] = []
    sections = [s for s in document["content"].split("\n\n") if s.strip()]
    for section in sections:
        label = section.split(" :", 1)[0].strip()
        if label == "Avertissement" and not include_disclaimer:
            continue
        index = len(chunks)
        chunks.append(
            {
                "chunk_id": f"{document['id']}::{index:02d}",
                "text": f"{document['title']} — {section}",
                "section": label,
                "index": index,
            }
        )
    return chunks


def to_chroma_payload(
    documents: list[MedicalDocument] | None = None, *, chunked: bool = False
) -> dict[str, list[Any]]:
    """Prépare les données pour ``collection.add()`` / ``upsert()`` de ChromaDB.

    Les métadonnées ne contiennent que des types scalaires (str, int), comme l'exige
    ChromaDB : la liste de mots-clés est donc jointe en une chaîne.

    Args:
        documents: Fiches à indexer (par défaut : toute la base).
        chunked: Si ``True``, indexe un chunk par section ; sinon une entrée par fiche.

    Returns:
        Dictionnaire avec les clés ``ids``, ``documents`` et ``metadatas``.
    """
    docs = documents if documents is not None else MEDICAL_KNOWLEDGE_BASE
    ids: list[str] = []
    texts: list[str] = []
    metadatas: list[dict[str, Any]] = []
    for doc in docs:
        base_meta: dict[str, Any] = {
            "doc_id": doc["id"],
            "title": doc["title"],
            "category": doc["category"],
            "keywords": ", ".join(doc["keywords"]),
            "source": doc["source"],
            "source_url": doc["source_url"],
            "language": doc["language"],
            "content_status": doc["content_status"],
            "verification_note": doc["verification_note"],
        }
        if chunked:
            for chunk in get_chunks(doc):
                ids.append(chunk["chunk_id"])
                texts.append(chunk["text"])
                metadatas.append({**base_meta, "section": chunk["section"], "chunk_index": chunk["index"]})
        else:
            ids.append(doc["id"])
            texts.append(doc["content"])
            metadatas.append(base_meta)
    return {"ids": ids, "documents": texts, "metadatas": metadatas}


def validate_knowledge_base(
    min_words: int = 150, max_words: int = 350
) -> list[str]:
    """Vérifie la structure, la cohérence et la provenance documentaire.

    Cette validation est technique : elle ne constitue pas une validation médicale
    du contenu ni une vérification en ligne des sources.
    """
    issues: list[str] = []
    seen_ids: set[str] = set()
    present_categories: set[str] = set()

    for index, doc in enumerate(MEDICAL_KNOWLEDGE_BASE, start=1):
        if not isinstance(doc, dict):
            issues.append(f"Entrée {index}: la fiche doit être un dictionnaire")
            continue

        doc_id = doc.get("id") if isinstance(doc.get("id"), str) else f"<entrée {index}>"
        missing = [field for field in _REQUIRED_FIELDS if field not in doc]
        for field in missing:
            issues.append(f"{doc_id}: champ manquant « {field} »")
        if missing:
            # Évite les KeyError et signale les champs manquants sans interrompre l'audit.
            continue

        normalized_id = doc_id.strip().casefold()
        if not normalized_id:
            issues.append(f"Entrée {index}: identifiant vide")
        elif normalized_id in seen_ids:
            issues.append(f"{doc_id}: identifiant dupliqué (insensible à la casse)")
        seen_ids.add(normalized_id)

        category = doc.get("category")
        if not isinstance(category, str) or category not in CATEGORIES:
            issues.append(f"{doc_id}: catégorie inconnue ou invalide « {category} »")
        else:
            present_categories.add(category)

        keywords = doc.get("keywords")
        if not isinstance(keywords, list) or not keywords or not all(
            isinstance(k, str) and k.strip() for k in keywords
        ):
            issues.append(f"{doc_id}: mots-clés invalides")

        for field in ("title", "content", "source", "language", "content_status", "verification_note"):
            if not isinstance(doc.get(field), str) or not doc[field].strip():
                issues.append(f"{doc_id}: champ « {field} » vide ou invalide")

        if doc.get("language") != "fr":
            issues.append(f"{doc_id}: langue inattendue « {doc.get('language')} »")

        source_url = doc.get("source_url")
        parsed_url = urlparse(source_url) if isinstance(source_url, str) else None
        if not parsed_url or parsed_url.scheme != "https" or not parsed_url.netloc:
            issues.append(f"{doc_id}: source_url invalide (URL HTTPS attendue)")

        content = doc.get("content")
        if isinstance(content, str):
            words = len(content.split())
            if not min_words <= words <= max_words:
                issues.append(f"{doc_id}: {words} mots (attendu {min_words}-{max_words})")
            if "Avertissement :" not in content:
                issues.append(f"{doc_id}: avertissement éducatif absent du contenu")

        if doc.get("content_status") != CONTENT_STATUS:
            issues.append(f"{doc_id}: statut de validation inattendu")

    for category in CATEGORIES:
        if category not in present_categories:
            issues.append(f"Catégorie sans document : {category}")

    return issues


if __name__ == "__main__":
    problems = validate_knowledge_base()
    print(f"Documents : {len(MEDICAL_KNOWLEDGE_BASE)} | Catégories : {len(get_categories())}")
    for category in get_categories():
        print(f"  - {category}: {len(get_documents_by_category(category))} fiche(s)")
    if problems:
        print("\nAnomalies détectées :")
        for problem in problems:
            print(f"  ! {problem}")
        raise SystemExit(1)
    print("\nValidation OK : structure, identifiants et catégories conformes.")