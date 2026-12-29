"""Text of the SmartFind project report (RVCE AIML experiential learning format).

build_report.py reads this file and fills the department's Word template.
Markup inside strings: **bold**, [@key] or [@a,b] citations (numbered in order of first use),
[#label] the number of a figure, table, equation or listing.
Blocks: ("h2", title, label?) ("h3", title) ("p", text) ("bul", [items]) ("num", [items])
        ("fig", file, caption, label, width_inches) ("tab", caption, label, header, rows, widths?)
        ("eq", unicodemath, label) ("code", caption, label, text)
"""

TITLE = "SmartFind: A Hierarchy-Aware Multimodal Lost-and-Found System for a College Campus"
SHORT_TITLE = "SmartFind: Hierarchy-Aware Multimodal Lost-and-Found"

STUDENTS = [("Siddharodh Punneshetty", "1RV24CS272"), ("Shreyas S V", "1RV24CS268"), ("Srujan Nayak", "1RV24CS289")]
GUIDE = ("Dr. Suma B", "Associate Professor", "Department of CSE")

ABSTRACT = [
    "Every day, students and staff on a college campus lose small things such as water bottles, chargers, ID cards, "
    "earphones and calculators. Most campuses still return them through notice boards, messaging groups or a "
    "lost-property cupboard. Published campus lost-and-found systems mostly put this notice board online: users post "
    "items, browse and filter lists, and an administrator approves claims. A few add text or image similarity, but "
    "none of them treats the campus layout and the item categories as structured knowledge, separates look-alike items "
    "or checks ownership automatically. Three problems therefore remain: the owner and the finder describe the same "
    "item in different words, many items look alike, and anyone can claim an item by saying it is theirs. The "
    "objective of this project is to build SmartFind, a hierarchy-aware multimodal lost-and-found system that matches "
    "an owner's words to a finder's photo, tells look-alike items apart, ranks candidates with category, place and time "
    "clues, labels each found photo with a category, and checks ownership before the item is handed over.",
    "A finder uploads a photo with the place and time; an owner describes the lost item in words and may add an old "
    "photo. SigLIP, a vision-language model, turns photos and sentences into 768-number vectors and matches them by "
    "meaning. When the owner gives a photo, DINOv2 compares the look of the two photos, and U2-Net background removal "
    "followed by DISK keypoints, LightGlue matching and a RANSAC geometry test checks whether both photos show the same "
    "physical object. A LightGBM LambdaRank model orders the shortlist using seven clues, where category and place "
    "distances are measured as steps in a category tree and in a tree of the RV College of Engineering campus. A small "
    "neural network trained with tree-distance soft targets predicts the category of each found photo, and a hidden-detail "
    "question, checked by fuzzy spelling, MiniLM sentence similarity and a DeBERTa natural language inference model, "
    "protects the handover. The system is written in Python with PyTorch, Hugging Face Transformers, LightGBM, OpenCV "
    "and Kornia, served by a FastAPI server and a Streamlit web page, and runs on a laptop CPU without a GPU. It can be "
    "used by any college, office or hostel that runs a lost-property service.",
    "On a 99-item demonstration set built from 117 freely licensed photos (291 images with augmented copies), split by "
    "item, SigLIP ranks the correct item first for 93.1% of the 58 test descriptions, compared with 75.9% for the "
    "text-only matching used by existing systems and by our earlier database version, and 79.3% for CLIP. On items "
    "that have look-alikes it is still correct 90.0% of the time. Photo queries reach a Recall@1 of 1.000 with DINOv2; "
    "photos of the same object share a median of 445 verified keypoint matches while different objects never exceed 33, "
    "so a threshold of 100 matches separates them safely. The hierarchy-aware classifier labels 90.7% of test photos "
    "correctly against 33.7% for a decision tree and 65.1% for Naive Bayes. The owner check accepts 97.8% of simulated "
    "real owners and only 0.6% of simulated impostors, compared with 12.1% for a fuzzy-matching check. A text search "
    "takes about 2 s and a search with a photo about 7 s on the laptop.",
]

ACRONYMS = [
    ("AI", "Artificial Intelligence"), ("ML", "Machine Learning"), ("API", "Application Programming Interface"),
    ("CLIP", "Contrastive Language–Image Pre-training"), ("SigLIP", "Sigmoid Loss for Language–Image Pre-training"),
    ("DINOv2", "Self-DIstillation with NO labels, version 2"), ("ViT", "Vision Transformer"),
    ("GeM", "Generalised Mean (pooling)"), ("DISK", "DIScrete Keypoints (learned keypoint detector)"),
    ("RANSAC", "RANdom SAmple Consensus"), ("MAGSAC", "Marginalising Sample Consensus"),
    ("U2-Net", "U-square Net (nested U-structure network for salient objects)"),
    ("LightGBM", "Light Gradient Boosting Machine"), ("GBDT", "Gradient Boosted Decision Trees"),
    ("MLP", "Multi-Layer Perceptron"), ("GELU", "Gaussian Error Linear Unit"),
    ("NLI", "Natural Language Inference"), ("SBERT", "Sentence-BERT"),
    ("BERT", "Bidirectional Encoder Representations from Transformers"), ("VLM", "Vision–Language Model"),
    ("R@K", "Recall at rank K"), ("MRR", "Mean Reciprocal Rank"), ("DCG", "Discounted Cumulative Gain"),
    ("nDCG", "normalised Discounted Cumulative Gain"), ("hP / hR / hF1", "hierarchical Precision / Recall / F1"),
    ("TAR", "True Acceptance Rate"), ("FAR", "False Acceptance Rate"), ("LCA", "Lowest Common Ancestor"),
    ("CPU", "Central Processing Unit"), ("GPU", "Graphics Processing Unit"), ("RAM", "Random Access Memory"),
    ("JSON", "JavaScript Object Notation"), ("HTTP", "HyperText Transfer Protocol"),
    ("CSV", "Comma-Separated Values"), ("YAML", "YAML Ain't Markup Language"),
    ("ONNX", "Open Neural Network Exchange"), ("DBMS", "Database Management System"),
    ("RVCE", "RV College of Engineering"), ("UI", "User Interface"),
]

REFS = {
    # campus lost-and-found systems
    "c_ijiris": 'B. Shadaksharappa, V. Harinee Devi, S. Anusha, M. Kaviya, G. Lakshna Priya, and V. Yamuna, "Mobile application for efficient lost and found item management," *Int. J. Innov. Res. Inf. Secur. (IJIRIS)*, vol. 11, no. 9, pp. 483-486, Nov. 2025.',
    "c_sbert": 'B. M. P. Dhanawardhana, K. A. D. Chalana, I. D. S. P. Abeywardena, N. Lankasena, and M. H. Paul, "Enhancing lost and found systems with multi-modal deep learning: Integrating SBERT and Siamese networks for improved semantic matching," *Adv. Artif. Intell. Mach. Learn.*, vol. 5, no. 2, pp. 3736-3754, May 2025.',
    "c_aufound": 'E. Castro, K. David, K. De Silva, L. Roxas, and J. Macaspac, "AUFound: Retrieval of misplaced personal belongings through mobile application and web-based management system designed for Angeles University Foundation," in *Proc. Int. Conf. Ind. Eng. Oper. Manage. (IEOM)*, Istanbul, Turkey, Mar. 2022.',
    "c_campustrace": 'T. Abhiram, E. B. Ashok Krishnan, K. M. Manjith, A. P. Vishnu, and A. Ambarish, "CampusTrace: Application for lost and found items on campus," *J. Trends Comput. Sci. Smart Technol.*, vol. 6, no. 2, pp. 168-179, 2024.',
    "c_mitadt": 'D. Pede, V. Ranawat, R. Shete, S. Gole, and T. Kolhe, "Lost and found web application," *Int. J. Innov. Sci. Res. Technol.*, vol. 10, no. 5, pp. 1242-1244, May 2025.',
    "c_campusconnect": 'K. D. Saranya *et al.*, "CampusConnect: Intelligent campus assistant," *Int. J. Innov. Sci. Res. Technol.*, vol. 11, no. 3, pp. 1585-1595, Mar. 2026.',
    "c_unsrat": 'V. B. R. Palembatas *et al.*, "Developing a web-based lost and found system for university (case study: Sam Ratulangi University)," *J. Publikasi Sist. Inf. Manaj. Bisnis*, vol. 5, no. 3, pp. 239-250, Sep. 2026.',
    "lostnet": 'M. Zhou *et al.*, "LostNet: A smart way for lost and find," *PLOS ONE*, vol. 19, no. 10, Art. no. e0310998, Oct. 2024.',
    # surveys
    "vlmsurvey": 'J. Zhang, J. Huang, S. Jin, and S. Lu, "Vision-language models for vision tasks: A survey," *IEEE Trans. Pattern Anal. Mach. Intell.*, vol. 46, no. 8, pp. 5625-5644, Aug. 2024.',
    "instsurvey": 'W. Chen *et al.*, "Deep learning for instance retrieval: A survey," *IEEE Trans. Pattern Anal. Mach. Intell.*, vol. 45, no. 6, pp. 7270-7292, Jun. 2023.',
    "finegrained": 'X.-S. Wei *et al.*, "Fine-grained image analysis with deep learning: A survey," *IEEE Trans. Pattern Anal. Mach. Intell.*, vol. 44, no. 12, pp. 8927-8948, Dec. 2022.',
    "hiersurvey": 'C. N. Silla Jr. and A. A. Freitas, "A survey of hierarchical classification across different application domains," *Data Min. Knowl. Discov.*, vol. 22, no. 1, pp. 31-72, 2011.',
    "ltr": 'T.-Y. Liu, "Learning to rank for information retrieval," *Found. Trends Inf. Retr.*, vol. 3, no. 3, pp. 225-331, 2009.',
    "kmeanssurvey": 'A. M. Ikotun, A. E. Ezugwu, L. Abualigah, B. Abuhaija, and J. Heming, "K-means clustering algorithms: A comprehensive review, variants analysis, and advances in the era of big data," *Inf. Sci.*, vol. 622, pp. 178-210, Apr. 2023.',
    # models and methods
    "clip": 'A. Radford *et al.*, "Learning transferable visual models from natural language supervision," in *Proc. 38th Int. Conf. Mach. Learn. (ICML)*, Jul. 2021, pp. 8748-8763.',
    "siglip": 'X. Zhai, B. Mustafa, A. Kolesnikov, and L. Beyer, "Sigmoid loss for language image pre-training," in *Proc. IEEE/CVF Int. Conf. Comput. Vis. (ICCV)*, Paris, France, Oct. 2023, pp. 11975-11986.',
    "transformer": 'A. Vaswani *et al.*, "Attention is all you need," in *Proc. Adv. Neural Inf. Process. Syst. (NeurIPS)*, Long Beach, CA, USA, Dec. 2017, pp. 5998-6008.',
    "vit": 'A. Dosovitskiy *et al.*, "An image is worth 16x16 words: Transformers for image recognition at scale," in *Proc. Int. Conf. Learn. Represent. (ICLR)*, May 2021.',
    "dino": 'M. Oquab *et al.*, "DINOv2: Learning robust visual features without supervision," *Trans. Mach. Learn. Res.*, 2024.',
    "gem": 'F. Radenović, G. Tolias, and O. Chum, "Fine-tuning CNN image retrieval with no human annotation," *IEEE Trans. Pattern Anal. Mach. Intell.*, vol. 41, no. 7, pp. 1655-1668, Jul. 2019.',
    "u2net": 'X. Qin, Z. Zhang, C. Huang, M. Dehghan, O. R. Zaiane, and M. Jagersand, "U2-Net: Going deeper with nested U-structure for salient object detection," *Pattern Recognit.*, vol. 106, Art. no. 107404, Oct. 2020.',
    "disk": 'M. J. Tyszkiewicz, P. Fua, and E. Trulls, "DISK: Learning local features with policy gradient," in *Proc. Adv. Neural Inf. Process. Syst. (NeurIPS)*, Dec. 2020, pp. 14254-14265.',
    "lightglue": 'P. Lindenberger, P.-E. Sarlin, and M. Pollefeys, "LightGlue: Local feature matching at light speed," in *Proc. IEEE/CVF Int. Conf. Comput. Vis. (ICCV)*, Paris, France, Oct. 2023, pp. 17627-17638.',
    "ransac": 'M. A. Fischler and R. C. Bolles, "Random sample consensus: A paradigm for model fitting with applications to image analysis and automated cartography," *Commun. ACM*, vol. 24, no. 6, pp. 381-395, Jun. 1981.',
    "magsac": 'D. Barath, J. Matas, and J. Noskova, "MAGSAC: Marginalizing sample consensus," in *Proc. IEEE/CVF Conf. Comput. Vis. Pattern Recognit. (CVPR)*, Long Beach, CA, USA, Jun. 2019, pp. 10197-10205.',
    "friedman": 'J. H. Friedman, "Greedy function approximation: A gradient boosting machine," *Ann. Statist.*, vol. 29, no. 5, pp. 1189-1232, Oct. 2001.',
    "lambdarank": 'C. J. C. Burges, "From RankNet to LambdaRank to LambdaMART: An overview," Microsoft Research, Redmond, WA, USA, Tech. Rep. MSR-TR-2010-82, 2010.',
    "lgbm": 'G. Ke *et al.*, "LightGBM: A highly efficient gradient boosting decision tree," in *Proc. Adv. Neural Inf. Process. Syst. (NeurIPS)*, Long Beach, CA, USA, Dec. 2017, pp. 3146-3154.',
    "ndcg": 'K. Järvelin and J. Kekäläinen, "Cumulated gain-based evaluation of IR techniques," *ACM Trans. Inf. Syst.*, vol. 20, no. 4, pp. 422-446, Oct. 2002.',
    "mistakes": 'L. Bertinetto, R. Mueller, K. Tertikas, S. Samangooei, and N. A. Lord, "Making better mistakes: Leveraging class hierarchies with deep networks," in *Proc. IEEE/CVF Conf. Comput. Vis. Pattern Recognit. (CVPR)*, Seattle, WA, USA, Jun. 2020, pp. 12506-12515.',
    "hf1": 'S. Kiritchenko, S. Matwin, R. Nock, and A. F. Famili, "Learning and evaluation in the presence of class hierarchies: Application to text categorization," in *Proc. 19th Conf. Canadian Soc. Comput. Stud. Intell.*, Quebec City, Canada, Jun. 2006, pp. 395-406.',
    "gelu": 'D. Hendrycks and K. Gimpel, "Gaussian error linear units (GELUs)," arXiv:1606.08415, 2016.',
    "dropout": 'N. Srivastava, G. Hinton, A. Krizhevsky, I. Sutskever, and R. Salakhutdinov, "Dropout: A simple way to prevent neural networks from overfitting," *J. Mach. Learn. Res.*, vol. 15, no. 56, pp. 1929-1958, 2014.',
    "adamw": 'I. Loshchilov and F. Hutter, "Decoupled weight decay regularization," in *Proc. Int. Conf. Learn. Represent. (ICLR)*, New Orleans, LA, USA, May 2019.',
    "sbert": 'N. Reimers and I. Gurevych, "Sentence-BERT: Sentence embeddings using Siamese BERT-networks," in *Proc. Conf. Empirical Methods Natural Lang. Process. (EMNLP-IJCNLP)*, Hong Kong, China, Nov. 2019, pp. 3982-3992.',
    "minilm": 'W. Wang, F. Wei, L. Dong, H. Bao, N. Yang, and M. Zhou, "MiniLM: Deep self-attention distillation for task-agnostic compression of pre-trained transformers," in *Proc. Adv. Neural Inf. Process. Syst. (NeurIPS)*, Dec. 2020, pp. 5776-5788.',
    "deberta": 'P. He, J. Gao, and W. Chen, "DeBERTaV3: Improving DeBERTa using ELECTRA-style pre-training with gradient-disentangled embedding sharing," in *Proc. Int. Conf. Learn. Represent. (ICLR)*, Kigali, Rwanda, May 2023.',
    "smolvlm": 'A. Marafioti *et al.*, "SmolVLM: Redefining small and efficient multimodal models," arXiv:2504.05299, 2025.',
    "kmeanspp": 'D. Arthur and S. Vassilvitskii, "k-means++: The advantages of careful seeding," in *Proc. 18th Annu. ACM-SIAM Symp. Discrete Algorithms (SODA)*, New Orleans, LA, USA, Jan. 2007, pp. 1027-1035.',
    "silhouette": 'P. J. Rousseeuw, "Silhouettes: A graphical aid to the interpretation and validation of cluster analysis," *J. Comput. Appl. Math.*, vol. 20, pp. 53-65, Nov. 1987.',
    "pytorch": 'A. Paszke *et al.*, "PyTorch: An imperative style, high-performance deep learning library," in *Proc. Adv. Neural Inf. Process. Syst. (NeurIPS)*, Vancouver, Canada, Dec. 2019, pp. 8024-8035.',
    "hftransformers": 'T. Wolf *et al.*, "Transformers: State-of-the-art natural language processing," in *Proc. Conf. Empirical Methods Natural Lang. Process.: System Demonstrations (EMNLP)*, Nov. 2020, pp. 38-45.',
    "sklearn": 'F. Pedregosa *et al.*, "Scikit-learn: Machine learning in Python," *J. Mach. Learn. Res.*, vol. 12, pp. 2825-2830, Oct. 2011.',
    "kornia": 'E. Riba, D. Mishkin, D. Ponsa, E. Rublee, and G. Bradski, "Kornia: An open source differentiable computer vision library for PyTorch," in *Proc. IEEE Winter Conf. Appl. Comput. Vis. (WACV)*, Snowmass Village, CO, USA, Mar. 2020, pp. 3674-3683.',
}

# ============================================================================ chapters
CHAPTERS = []

CHAPTERS.append(("Introduction", [
    ("p", "A college campus is a busy place. Thousands of students and staff move between classrooms, laboratories, the "
          "library, canteens, hostels and sports grounds every day, and small personal items are lost all the time: water "
          "bottles, chargers, earphones, ID cards, calculators, umbrellas and keys. Most of these items are found by someone "
          "else within hours. The hard part is not finding the item but connecting the finder with the owner, and making "
          "sure that the person who collects the item really owns it."),
    ("p", "At RV College of Engineering, as at most colleges, this is handled informally. Finders hand items to a "
          "department office or the security cabin, post a photo in a messaging group, or pin a note on a notice board. "
          "Owners have to visit several offices, scroll through long chat histories and look at many photos of items that "
          "look like theirs. Many items are never returned, and some are handed to the wrong person because nobody checks "
          "the claim."),
    ("p", "This project builds **SmartFind**, a lost-and-found system that uses artificial intelligence (AI) and machine "
          "learning (ML) to solve this matching problem. A finder uploads a photo of the found item with the place and time. "
          "An owner describes the lost item in their own words and may add an old photo of it. SmartFind finds the "
          "photos that match the description by meaning, tells apart items that look alike, ranks the candidates using the "
          "category, place and time, and finally asks the claimant a question about a hidden detail that only the real owner "
          "can answer. An earlier version of SmartFind, built for the database management course, stored the reports in a "
          "PostgreSQL database and matched them by text alone; the version described in this report adds image "
          "understanding and learning on top of that design."),
    ("h2", "State of Art Developments"),
    ("p", "Published work related to this project falls into three groups: campus lost-and-found applications, AI-based "
          "matching of lost and found items, and the general AI methods for matching text and images, recognising objects, "
          "ranking and classifying with hierarchies. This section reviews each group and identifies the gap that SmartFind "
          "fills."),
    ("h3", "Campus Lost-and-Found Applications"),
    ("p", "Most recent papers on campus lost and found build a web or mobile application that replaces the notice board. "
          "Shadaksharappa *et al.* [@c_ijiris] describe a mobile application in which users post lost and found items with "
          "photos and receive alerts; matching is done by the campus zone, which is a flat label. AUFound [@c_aufound] "
          "replaces a paper logbook at Angeles University Foundation with a mobile application and an administrator website "
          "that tracks whether items are claimed, unclaimed or donated, and evaluates it with a user survey. CampusTrace "
          "[@c_campustrace] is a PHP and MySQL website in which users post and browse items and an administrator approves "
          "every claim. Pede *et al.* [@c_mitadt] build a similar three-tier web application with users, items and claims "
          "tables, search filters and administrator verification. CampusConnect [@c_campusconnect] is a wider campus portal "
          "in which lost and found is one feature beside notices, notes and a chatbot. UnsratFound [@c_unsrat] is a Laravel "
          "and MySQL system with reporting, claiming and administrator checks, evaluated with functional tests and a "
          "usability score of 86.5."),
    ("p", "These systems make reporting easier, but the matching itself is left to people. Search is done with keywords "
          "or with filters on category, date and place, so an owner who writes \"black Milton bottle\" does not find a "
          "post that says \"dark steel flask\". Ownership is checked by an administrator who has no information beyond "
          "the claimant's word."),
    ("h3", "AI-Based Matching of Lost and Found Items"),
    ("p", "Two lines of work use machine learning for the matching step. Dhanawardhana *et al.* [@c_sbert] combine "
          "Sentence-BERT [@sbert] text similarity, a Siamese convolutional network for image similarity, and fuzzy matching "
          "of place names in a trained neural network, and evaluate it on pairs of bag reports. LostNet [@lostnet] "
          "matches photos of lost and found items with a deep network and studies how well image features alone can "
          "pair them. Both show that learned similarity beats keyword search, but both treat location as text or ignore it, "
          "neither separates look-alike items with a geometric check, and neither verifies ownership."),
    ("h3", "Matching Text to Images"),
    ("p", "Vision-language models learn a shared vector space for images and sentences. CLIP [@clip] trains an image "
          "encoder and a text encoder on 400 million image-caption pairs from the web, so that an image and its caption "
          "receive similar vectors; this allows a sentence to find matching photos without any training on the target "
          "data, which is called zero-shot retrieval. Both encoders are transformers [@transformer]; the image encoder is a "
          "vision transformer [@vit] that cuts the image into small patches and treats them like words. SigLIP [@siglip] "
          "keeps the same design but replaces CLIP's softmax contrastive loss with a simple sigmoid loss on each "
          "image-caption pair, which trains more efficiently and gives better zero-shot retrieval at the same model size. "
          "Zhang *et al.* [@vlmsurvey] survey how such models are used for vision tasks and show that zero-shot retrieval "
          "has become a strong baseline for many applications."),
    ("h3", "Recognising the Same Object"),
    ("p", "A lost-and-found system must decide whether two photos show the same physical object, not just the same kind "
          "of object. This is called instance retrieval, and Chen *et al.* [@instsurvey] survey the deep learning methods "
          "for it. Fine-grained image analysis [@finegrained] studies the related problem of separating visually similar "
          "sub-categories. DINOv2 [@dino] is a self-supervised vision transformer whose features describe how an image "
          "looks, and generalised-mean (GeM) pooling [@gem] is a common way to turn its patch features into one vector. "
          "For a strict check, local features are used: DISK [@disk] finds distinctive keypoints, LightGlue [@lightglue] "
          "matches them between two photos, and RANSAC [@ransac] or its newer variant MAGSAC [@magsac] keeps only the "
          "matches that fit one rigid object. U2-Net [@u2net] finds the main object in a photo, which can be used to remove "
          "the background before matching."),
    ("h3", "Learning to Rank, Hierarchies and Clustering"),
    ("p", "Learning to rank [@ltr] trains a model to order a list of candidates rather than to predict a single label. "
          "LambdaRank [@lambdarank] weights each training pair by how much swapping it changes the normalised discounted "
          "cumulative gain (nDCG) [@ndcg], which focuses training on the top of the list, and LightGBM [@lgbm] provides a "
          "fast gradient-boosted decision tree [@friedman] implementation. When classes form a tree, Silla and Freitas "
          "[@hiersurvey] show that hierarchy-aware methods and hierarchical precision and recall [@hf1] give a fairer picture "
          "than flat accuracy, and Bertinetto *et al.* [@mistakes] train with soft labels built from tree distance so that "
          "mistakes land close to the true class. For grouping duplicate posts, k-means clustering and its variants are "
          "reviewed by Ikotun *et al.* [@kmeanssurvey]."),
    ("p", "Table [#tab:lit] compares the existing lost-and-found systems with SmartFind on the features that matter for "
          "matching and handover."),
    ("tab", "Comparison of existing lost-and-found systems with SmartFind", "tab:lit",
     ["System", "Text matching", "Image matching", "Place used as", "Ownership check"],
     [["Shadaksharappa et al. [@c_ijiris]", "No", "No", "Zone filter", "Manual"],
      ["Dhanawardhana et al. [@c_sbert]", "SBERT", "Siamese CNN", "Fuzzy name", "None"],
      ["AUFound [@c_aufound]", "No", "No", "No", "Manual"],
      ["CampusTrace [@c_campustrace]", "No", "No", "No", "Admin approval"],
      ["Pede et al. [@c_mitadt]", "Filters", "No", "Filter", "Admin approval"],
      ["CampusConnect [@c_campusconnect]", "No", "No", "No", "Not described"],
      ["UnsratFound [@c_unsrat]", "Keyword", "No", "Not stated", "Admin approval"],
      ["LostNet [@lostnet]", "No", "Deep network", "No", "None"],
      ["**SmartFind (this work)**", "**SigLIP**", "**DINOv2 + LightGlue**", "**Tree distance**", "**Hidden-detail NLI check**"]],
     [1.75, 1.05, 1.25, 1.05, 1.4]),
    ("h2", "Motivation"),
    ("p", "The motivation for this project came from everyday experience on our own campus. Members of our team have lost "
          "bottles and chargers and spent days asking in department offices and messaging groups, often looking at photos of "
          "items that were almost, but not quite, theirs. At the same time, items sit unclaimed in offices because their "
          "owners never hear about them. Three observations stood out:"),
    ("bul", ["**People describe the same item differently.** An owner thinks of the brand and the sticker; a finder "
             "describes the colour and shape. Keyword search misses most of these matches.",
             "**Many items look alike.** A campus has dozens of black bottles, white chargers and blue backpacks, so a "
             "description such as \"black bottle\" matches many found items. The difference is in small details: a dent, "
             "a sticker, a scratch.",
             "**Claims are not checked.** If a found item is shown publicly, anyone can say \"that is mine\". A safe system "
             "has to ask something that only the real owner knows."]),
    ("p", "Modern vision-language models, self-supervised image features and keypoint matchers now run on an ordinary "
          "laptop, and they address exactly these three problems. This made it possible to build a system that is useful "
          "for a college campus without special hardware, and it gave us a chance to apply several AI and ML ideas from our "
          "course to one real problem."),
    ("h2", "Problem Statement"),
    ("p", "Given a set of found items, each with a photo, a place on campus, a time and a private detail known to the "
          "finder, and given an owner's free-text description of a lost item with an optional place, time, category and "
          "photo, the system must (i) rank the found items so that the owner's item appears at or near the top, even when "
          "the owner and the finder use different words and when several found items look alike; (ii) decide, when the "
          "owner gives a photo, whether a found item is the same physical object; (iii) assign a category to every found "
          "photo automatically; and (iv) decide whether a claimant's answer to a hidden-detail question shows that they "
          "own the item, accepting real owners while rejecting people who guess. All of this must run on a laptop without a "
          "GPU and respond within a few seconds."),
    ("h2", "Objectives"),
    ("p", "The objectives of the project are:"),
    ("num", ["To match an owner's text description to finders' photos by meaning, using a vision-language model, and to "
             "measure how much it improves on text-only matching.",
             "To tell look-alike items apart and confirm the same physical object from a second photo, using DINOv2 image "
             "features and keypoint matching with a geometric check.",
             "To model item categories and the RVCE campus as trees and use tree distance as ranking clues, combined by a "
             "learning-to-rank model (LightGBM LambdaRank).",
             "To label the category of every found photo automatically with a hierarchy-aware neural network classifier and "
             "compare it with standard baselines.",
             "To verify ownership before handover with a hidden-detail question checked by spelling and by meaning, and to "
             "measure its acceptance of owners and impostors.",
             "To build a working web application (API server and web page) that runs on a laptop CPU, and to evaluate every "
             "part with a fair, item-level split of the data."]),
    ("h2", "Scope"),
    ("p", "The project covers the complete path from a finder's upload to a verified handover for a single college campus. "
          "It includes the AI models, the ranking and classification training, the owner check, a FastAPI server, a "
          "Streamlit web page, a local file store and a PostgreSQL store with the pgvector extension, six experiments and a "
          "feasibility benchmark. The campus model follows the RVCE map with 31 places and their floors."),
    ("p", "The following are outside the scope of this project: user accounts and login, notifications by e-mail or SMS, a "
          "mobile application, deployment on a public server, and fine-tuning the large models on a GPU (the code for "
          "fine-tuning is written but was only tested briefly). The evaluation uses a public demonstration set of real "
          "photos, because collecting a full real campus dataset with look-alike items and real owner answers is ongoing."),
    ("h2", "Methodology"),
    ("p", "The project was carried out in five phases, shown in Fig. [#fig:method]."),
    ("fig", "fig1_1_methodology.png", "Phases of the project methodology", "fig:method", 6.3),
    ("num", ["**Study the problem.** We studied how lost items are handled on campus and reviewed published lost-and-found "
             "systems and the AI methods listed in Section 1.1.",
             "**Build the data.** We designed the category tree (8 groups, 39 leaf categories) and the RVCE campus tree, and "
             "built a demonstration set of 99 items from freely licensed photos, with two owner descriptions and a hidden "
             "detail per item.",
             "**Build the models.** We built and tested each AI part separately: text-to-photo retrieval, photo-to-photo "
             "retrieval with the same-object check, the ranking features and ranker, the category classifier, the owner "
             "check and duplicate detection.",
             "**Build the application.** We joined the parts into one engine, exposed it through a FastAPI server and built a "
             "Streamlit web page with separate panels for finders and owners.",
             "**Evaluate.** We ran six experiments on an item-level train, validation and test split, compared every part "
             "with baselines, and measured speed and memory on the laptop."]),
    ("h2", "Organisation of the Report"),
    ("p", "Chapter 2 explains the AI and ML methods used and their mathematics. Chapter 3 lists the software and hardware "
          "requirements. Chapter 4 describes the system architecture and the modules. Chapter 5 explains the implementation. "
          "Chapter 6 presents the dataset, the evaluation metrics and the results. Chapter 7 gives the limitations, future "
          "enhancements and a summary."),
]))

CHAPTERS.append(("Overview of AI and ML Component in the Problem Domain", [
    ("h2", "Introduction"),
    ("p", "SmartFind combines several AI and ML techniques, each solving one part of the lost-and-found problem. Table "
          "[#tab:aiparts] lists them. Most of the models are pre-trained on large public data and used as they are "
          "(zero-shot); the ranker and the category classifier are trained on our own data. This chapter explains the "
          "ideas and the mathematics behind each part."),
    ("tab", "AI and ML components of SmartFind", "tab:aiparts",
     ["Task", "Technique", "Model", "Trained by us?"],
     [["Match words to photos", "Vision-language embeddings", "SigLIP base", "No (zero-shot)"],
      ["Compare two photos", "Self-supervised image features", "DINOv2-small + GeM", "No"],
      ["Same physical object?", "Keypoint matching + geometry", "U2-Net, DISK, LightGlue, MAGSAC", "No"],
      ["Order the candidates", "Learning to rank", "LightGBM LambdaRank", "Yes"],
      ["Label the category", "Hierarchy-aware classification", "MLP with soft targets", "Yes"],
      ["Check the owner's answer", "Sentence similarity + NLI", "MiniLM, DeBERTa-v3-xsmall", "No"],
      ["Write an owner question", "Vision-language generation", "SmolVLM-256M", "No"],
      ["Find duplicate posts", "Clustering", "k-means++ with silhouette", "Unsupervised"]],
     [1.55, 1.75, 1.95, 1.15]),
    ("h2", "Relevant Technical and Mathematical Details"),
    ("h3", "Embeddings and Cosine Similarity"),
    ("p", "An embedding is a list of numbers that represents a photo or a sentence, chosen so that things with similar "
          "meaning get similar numbers. SmartFind compares two embeddings with cosine similarity, which measures the angle "
          "between the two vectors. For a description vector 𝐭 and a photo vector 𝐯_i it is"),
    ("eq", "s_i=(𝐭⋅𝐯_i)/(‖𝐭‖ ‖𝐯_i‖)", "eq:cos"),
    ("p", "The value is 1 when the vectors point the same way and close to 0 when they are unrelated. Because all stored "
          "photo vectors are normalised to length 1 when they are saved, scoring every found item for a new description is "
          "a single matrix-vector product, which takes milliseconds even for thousands of items."),
    ("h3", "Transformers and the SigLIP Model"),
    ("p", "SigLIP [@siglip] uses two transformer [@transformer] encoders. A transformer reads a sequence of tokens and lets "
          "every token look at every other token through self-attention:"),
    ("eq", "Attention(Q,K,V)=softmax((Q K^⊤)/√(d_k)) V", "eq:attn"),
    ("p", "where Q, K and V are the query, key and value matrices computed from the tokens and d_k is their width. The "
          "text encoder splits a description into word pieces, pads it to 64 tokens and passes it through 12 transformer "
          "layers. The image encoder is a vision transformer [@vit]: it resizes the photo to 224 × 224 pixels, cuts it into "
          "16 × 16 pixel patches (196 patches) and treats each patch as a token. Both encoders output a 768-number vector, "
          "as shown in Fig. [#fig:dual]."),
    ("fig", "fig2_1_dual_encoder.png", "Two-encoder design of SigLIP: a sentence and a photo are mapped into the same vector space", "fig:dual", 6.2),
    ("p", "The two encoders are trained together on a large set of image-caption pairs. For a batch of n images 𝐱_i and "
          "captions 𝐲_j, SigLIP treats every pair as a separate yes/no question (does this caption belong to this image?) "
          "and minimises"),
    ("eq", "L=−1/n ∑_(i=1)^n▒∑_(j=1)^n▒log⁡σ(z_ij (τ 𝐱_i⋅𝐲_j+b))", "eq:siglip"),
    ("p", "where σ(u)=1/(1+e^(−u)) is the sigmoid function, z_ij is +1 for a matching pair and −1 otherwise, and τ and b "
          "are a learned temperature and bias. CLIP [@clip] instead uses a softmax over the whole batch. Because SigLIP was "
          "trained on many photos with captions written by people, a description and a matching photo get similar vectors "
          "even when they share no words, which is exactly what lost and found needs. SmartFind also uses SigLIP for a "
          "colour clue: each photo is compared with 19 sentences of the form \"a photo of a red object\", and the softmax of "
          "these similarities is stored as the photo's colour probabilities."),
    ("h3", "DINOv2 Image Features and GeM Pooling"),
    ("p", "SigLIP is good at what a photo shows, but it was trained to match captions, so it pays little attention to "
          "small visual differences. DINOv2 [@dino] is a vision transformer trained without labels to give similar features to "
          "different views of the same image, so its features describe the look of an object: its shape, texture and "
          "colours. SmartFind uses DINOv2-small, which produces a 384-number class token and a 384-number feature for each "
          "patch. The patch features are combined with generalised-mean pooling [@gem]:"),
    ("eq", "f_k=(1/N ∑_(n=1)^N▒x_(n,k)^p )^(1/p)", "eq:gem"),
    ("p", "where x_(n,k) is feature k of patch n, N is the number of patches and p = 3. With p = 1 this is the average; "
          "larger p gives more weight to strong local responses. The class token and the pooled vector are joined into a "
          "768-number look descriptor, which is normalised and compared with cosine similarity."),
    ("h3", "Keypoint Matching and Geometric Verification"),
    ("p", "Two photos can look alike without showing the same object, for example two black wallets of the same model. To "
          "confirm the same physical object, SmartFind checks whether the two photos share many small details in a "
          "consistent arrangement (Fig. [#fig:verify]). First, U2-Net [@u2net] finds the main object, and everything else is "
          "painted grey so that a shared table or blanket cannot cause a match. Then DISK [@disk] finds up to 1024 keypoints "
          "(corners, letters, sticker edges, stitching) in each photo and describes each one with a 128-number vector, and "
          "LightGlue [@lightglue], a transformer that looks at both sets of keypoints together, pairs them up."),
    ("fig", "fig2_2_verification.png", "Same-object verification: cut-out, keypoints, matching and geometric check", "fig:verify", 6.3),
    ("p", "Some of these pairs are wrong. If both photos show one rigid object from two viewpoints, every correct pair of "
          "points 𝐱_a and 𝐱_b (in homogeneous coordinates) must satisfy the epipolar constraint"),
    ("eq", "𝐱_b^⊤ 𝐅 𝐱_a=0", "eq:fund"),
    ("p", "for one 3 × 3 fundamental matrix 𝐅. RANSAC [@ransac] repeatedly picks a small random set of pairs, fits 𝐅 to "
          "them and counts how many other pairs agree within one pixel; the best fit wins, and the pairs that agree with it "
          "are called inliers. SmartFind uses MAGSAC [@magsac], a variant that does not need a hand-set error threshold, and "
          "falls back to plain RANSAC if MAGSAC fails. The number of inliers is the evidence: photos of the same object share "
          "hundreds, different objects only a few."),
    ("h3", "Hierarchies and Tree Distance"),
    ("p", "Item categories and campus places are both stored as trees (Fig. [#fig:tree]). The distance between two nodes "
          "a and b is the number of edges on the path between them:"),
    ("eq", "d(a,b)=depth(a)+depth(b)−2 depth(lca(a,b))", "eq:tree"),
    ("p", "where lca(a,b) is the lowest common ancestor, the deepest node that is above both. Two leaf categories with the "
          "same parent, such as Chargers & cables and Power banks, are 2 steps apart; categories in different groups are 4 "
          "steps apart. This single number is used in two places: as a ranking clue (an owner who says \"Library, first "
          "floor\" is more likely to have lost an item found on another floor of the library than in the hostel), and as a "
          "training signal for the category classifier."),
    ("fig", "fig2_3_tree.png", "Part of the category tree with two example tree distances", "fig:tree", 5.8),
    ("h3", "Gradient Boosting and LambdaRank"),
    ("p", "The ranker combines several clues into one score. LightGBM [@lgbm] builds an ensemble of small decision trees "
          "one after another, where each new tree h_m is fitted to the errors of the trees before it [@friedman]:"),
    ("eq", "F_m (𝐱)=F_(m−1) (𝐱)+η h_m (𝐱)", "eq:boost"),
    ("p", "with learning rate η. For ranking, what matters is the order of the list and especially its top. Quality is "
          "measured with the discounted cumulative gain at rank k [@ndcg],"),
    ("eq", "DCG_k=∑_(r=1)^k▒(2^(g_r)−1)/log_2⁡(r+1)", "eq:dcg"),
    ("p", "where g_r is 1 if the item at position r is the right one and 0 otherwise; nDCG@k divides DCG@k by its best "
          "possible value, so it lies between 0 and 1. nDCG cannot be differentiated directly, so LambdaRank [@lambdarank] "
          "uses, for every pair of items i and j where i should be above j, the gradient"),
    ("eq", "λ_ij=−σ/(1+e^(σ(s_i−s_j))) |Δ nDCG_ij|", "eq:lambda"),
    ("p", "where s_i and s_j are the current scores and |Δ nDCG_ij| is the change in nDCG if the two items swapped places. "
          "Pairs near the top of the list change nDCG the most, so the trees concentrate on putting the right item first."),
    ("h3", "Neural Network Classifier with Soft Targets"),
    ("p", "The category classifier is a multi-layer perceptron (MLP). Each layer computes a weighted sum of its inputs and "
          "applies a non-linear activation. SmartFind uses the Gaussian error linear unit [@gelu]"),
    ("eq", "GELU(x)=x Φ(x)", "eq:gelu"),
    ("p", "where Φ is the standard normal cumulative distribution function, and dropout [@dropout], which randomly switches "
          "off a fraction of the units during training to reduce overfitting. The output layer gives one score per leaf "
          "category, and the softmax turns the scores into probabilities p_j. A standard classifier is trained with "
          "cross-entropy against a one-hot target, which treats every mistake as equally bad. Following Bertinetto *et al.* "
          "[@mistakes], SmartFind instead trains towards a soft target that gives some weight to nearby categories. For a "
          "photo whose true category is c, the target for category j is"),
    ("eq", "y_j=e^(−β d(c,j))/(∑_k▒e^(−β d(c,k)))", "eq:soft"),
    ("p", "with β = 1.5, so the true category gets most of the weight, its siblings a little, and distant categories almost "
          "none. A second term rewards the right top-level group:"),
    ("eq", "L=−∑_j▒y_j  log⁡p_j−λ log⁡P(top(c))", "eq:loss"),
    ("p", "where P(top(c)) is the sum of p_j over the leaves of the true top-level group and λ = 0.5. The weights are "
          "updated with AdamW [@adamw], a version of the Adam optimiser with decoupled weight decay."),
    ("h3", "Sentence Similarity and Natural Language Inference"),
    ("p", "The owner check compares a claimant's short answer with the stored answer. MiniLM [@minilm] is a small "
          "transformer trained in the Sentence-BERT [@sbert] way, so that sentences with the same meaning get vectors "
          "with high cosine similarity; it is fast enough to run on every answer. Natural language inference (NLI) goes "
          "further: an NLI model reads two sentences together and predicts whether the first entails, contradicts or is "
          "neutral to the second. SmartFind uses a DeBERTa-v3-xsmall [@deberta] cross-encoder trained for NLI. It accepts "
          "the same detail said in other words, such as \"kitten sticker on top\" for \"a sticker of a cat on the cap\", "
          "and rejects a different detail, such as \"dog sticker\", even though the two sentences share most of their "
          "words. SmolVLM-256M [@smolvlm], a small vision-language model, is used to write an owner question from the "
          "finder's close-up photo when the finder does not write one."),
    ("h3", "Clustering with k-means++"),
    ("p", "Two finders may post the same item. To study this, SmartFind groups posts with k-means, which looks for K "
          "groups C_k with centres 𝛍_k that minimise the total squared distance"),
    ("eq", "J=∑_(k=1)^K▒∑_(𝐱∈C_k)▒‖𝐱−𝛍_k ‖^2", "eq:kmeans"),
    ("p", "k-means++ [@kmeanspp] chooses the starting centres far apart, which gives better and more stable groups. The "
          "number of groups K is chosen with the silhouette score [@silhouette]. For a post i, let a(i) be its average "
          "distance to the other posts in its group and b(i) its average distance to the posts of the nearest other group; "
          "then"),
    ("eq", "sil(i)=(b(i)−a(i))/max⁡(a(i),b(i))", "eq:sil"),
    ("p", "and the K with the highest average silhouette is used."),
    ("h2", "Summary"),
    ("p", "SmartFind uses SigLIP embeddings to match words to photos, DINOv2 features and keypoint matching with a "
          "geometric test to compare photos and confirm the same object, tree distance to measure how close two categories "
          "or places are, LightGBM LambdaRank to order the candidates, a small MLP trained with tree-distance soft targets "
          "to label categories, MiniLM and an NLI model to check the owner's answer, and k-means++ to group duplicate posts. "
          "The next chapter lists the software and hardware needed to run these models."),
]))

CHAPTERS.append(("Software Requirements Specification of SmartFind", [
    ("p", "This chapter specifies what SmartFind must do (functional requirements), how well it must do it (non-functional "
          "requirements), and the software and hardware it needs."),
    ("h2", "Software Requirements"),
    ("h3", "Functional Requirements"),
    ("tab", "Functional requirements", "tab:fr", ["ID", "Requirement"],
     [["FR1", "A finder shall upload a photo of a found item with its place on campus and the time it was found, and may add a close-up of a hidden detail with a question and answer."],
      ["FR2", "The system shall keep a public copy of the photo for display and keep the original and the close-up private."],
      ["FR3", "The system shall predict the category of every found photo and write an owner question when the finder gives none."],
      ["FR4", "The system shall warn the finder when a new photo looks like an item that is already saved."],
      ["FR5", "An owner shall search with a free-text description and may add a category, place, time and photo."],
      ["FR6", "The system shall return the ten best matches, ordered by a learned ranker, with the public photo, place and time of each."],
      ["FR7", "When the owner gives a photo, the system shall mark found items that show the same physical object."],
      ["FR8", "A claimant shall answer the hidden question of a found item; the stored answer shall never be sent to the browser."],
      ["FR9", "The system shall accept or reject the answer, mark accepted items as returned, record every attempt, and lock an item after three wrong answers."],
      ["FR10", "The system shall provide commands to validate the data, train the ranker and the classifier, and run every experiment."]],
     [0.6, 5.8]),
    ("h3", "Non-Functional Requirements"),
    ("bul", ["**Performance:** a text search shall answer within about 3 seconds and a search with a photo within about 10 "
             "seconds on a laptop CPU, after the models are loaded.",
             "**Resource use:** the running system and every experiment shall fit in 8 GB of RAM and shall not need a GPU.",
             "**Privacy and security:** hidden answers and private photos shall stay on the server; answers longer than 12 "
             "words shall be rejected; repeated wrong answers shall lock the item.",
             "**Fair evaluation:** the data shall be split by item so that no photo of a test item is seen in training, and "
             "ties in a ranking shall be counted against the system.",
             "**Usability:** the web page shall use plain words, two clearly separated panels for owners and finders, and "
             "work on a phone or laptop browser.",
             "**Maintainability:** all settings (model names, thresholds, shortlist size) shall be in one YAML configuration "
             "file, and the main logic shall be covered by automatic tests.",
             "**Portability:** the system shall run on Windows and Linux with Python 3.10 or newer."]),
    ("h3", "Software Used"),
    ("p", "Table [#tab:sw] lists the software used to build and run SmartFind, with the versions installed on the "
          "development laptop."),
    ("tab", "Software used and versions", "tab:sw", ["Software", "Version", "Purpose"],
     [["Python", "3.13.0", "Programming language"],
      ["PyTorch [@pytorch] / torchvision", "2.11.0 / 0.26.0 (CPU)", "Running and training neural networks"],
      ["Hugging Face Transformers [@hftransformers]", "5.5.4", "SigLIP, CLIP, DINOv2, SmolVLM models"],
      ["sentence-transformers", "5.4.1", "MiniLM sentence vectors, DeBERTa NLI cross-encoder"],
      ["LightGBM", "4.7.0", "LambdaRank ranker"],
      ["scikit-learn [@sklearn]", "1.8.0", "Logistic regression, Naive Bayes, decision tree, k-means++, metrics"],
      ["OpenCV", "5.0.0", "Image handling, MAGSAC / RANSAC, YuNet face detector"],
      ["Kornia [@kornia]", "0.9.0", "DISK keypoints and LightGlue matcher"],
      ["ONNX Runtime", "1.24.4", "U2-Net object cut-out"],
      ["RapidFuzz", "3.14.6", "Fuzzy text matching in the owner check"],
      ["FastAPI / Uvicorn", "0.136.0 / 0.44.0", "API server"],
      ["Streamlit", "1.66.1", "Web page"],
      ["NumPy / pandas / Pillow", "2.3.4 / 3.1.0 / 10.4.0", "Arrays, tables and images"],
      ["Matplotlib", "3.11.2", "Charts for the report"],
      ["PostgreSQL + pgvector, psycopg", "pgvector 0.5.1, psycopg 3.3.6", "Optional database store"],
      ["pytest", "9.2.0", "Automatic tests"],
      ["Windows 11, Git", "-", "Operating system, version control"]],
     [2.35, 1.75, 2.3]),
    ("h2", "Hardware Requirements"),
    ("p", "SmartFind was designed to run without a GPU. Table [#tab:hw] gives the machine used for development and all "
          "experiments, the minimum for running the server, and what a user needs."),
    ("tab", "Hardware requirements", "tab:hw", ["Item", "Development machine", "Minimum for the server", "User"],
     [["Processor", "Intel Core i5, 10 cores / 12 threads", "4-core x86-64 CPU", "Any phone or laptop"],
      ["Memory", "16 GB RAM", "8 GB RAM", "-"],
      ["Storage", "SSD, about 5 GB for models and cache", "5 GB free", "-"],
      ["GPU", "None", "None (optional for fine-tuning)", "-"],
      ["Camera", "Phone camera for test photos", "-", "Phone camera"],
      ["Network", "Wi-Fi (first model download)", "Campus network", "Web browser"]],
     [1.0, 2.0, 1.85, 1.55]),
    ("p", "The models take about 2.5 GB on disk after the first download. The benchmark in Chapter 6 shows that the whole "
          "experiment plan stays under 5.2 GB of RAM, so the minimum of 8 GB leaves room for the operating system and a "
          "browser."),
]))

CHAPTERS.append(("Design of SmartFind", [
    ("p", "This chapter describes the overall architecture of SmartFind and the function of each module."),
    ("h2", "System Architecture"),
    ("p", "SmartFind has four layers, shown in Fig. [#fig:arch]. The browser shows a Streamlit web page, which only draws "
          "the screens and sends every action to the API server. The FastAPI server receives form fields and photos and "
          "calls the SmartFind engine, which loads all the models once and keeps them in memory. The engine saves found "
          "items, claims, embeddings and photos in plain files by default; a PostgreSQL store with the pgvector extension, "
          "built on the schema of our earlier database version, can be switched on in the configuration."),
    ("fig", "fig4_1_architecture.png", "Layered architecture of SmartFind", "fig:arch", 6.3),
    ("p", "Keeping all AI work in the engine has two advantages. The web page stays simple and could be replaced by a "
          "mobile application without changing anything else, and the models are loaded only once, so only the first "
          "request after start-up is slow. Training happens offline: the experiment commands train the ranker and the "
          "category classifier and save them to the models folder, and the server loads them at start-up. Table "
          "[#tab:api] lists the six API endpoints."),
    ("tab", "API endpoints", "tab:api", ["Method and path", "Input", "Output"],
     [["GET /taxonomy", "-", "Category and campus place lists for the drop-down menus"],
      ["POST /found", "Photo, place, time, optional close-up, question, answer, note", "New item ID, predicted category, duplicate warning"],
      ["POST /search", "Description, optional category, place, time, photo", "Top 10 matches with score, place, time, same-object flag"],
      ["GET /image/{id}", "Item ID", "The public photo only"],
      ["GET /claim/{id}", "Item ID", "The hidden question"],
      ["POST /claim/{id}", "Item ID, answer", "Accepted or not, and a message; never the stored answer"]],
     [1.45, 2.45, 2.5]),
    ("h2", "Functional Description of the Modules"),
    ("h3", "Finder Upload Module"),
    ("p", "The upload module handles a new found item (Fig. [#fig:upload]). The photo is saved three times: a public copy "
          "that everyone sees, the private original used for the same-object check, and the private close-up of the "
          "hidden detail. The engine computes the SigLIP and DINOv2 embeddings and the colour probabilities, predicts the "
          "category with the classifier, and, if the finder gave no question, asks SmolVLM to write one from the close-up. "
          "The object is cut out and its DISK keypoints are cached, so that later searches with a photo are faster. Finally "
          "the module compares the new photo with all saved items and warns the finder if the DINOv2 similarity to any of "
          "them is 0.85 or more, which suggests the same item was already posted."),
    ("fig", "fig4_2_upload_flow.png", "Flowchart of the finder upload module", "fig:upload", 5.6),
    ("h3", "Search and Retrieval Module"),
    ("p", "The search module handles an owner's search (Fig. [#fig:search]). The description is turned into a SigLIP text "
          "vector and compared with every saved photo vector using Equation [#eq:cos]. The 50 most similar items form the "
          "shortlist; this keeps the slower steps fast while losing almost nothing, because in our tests the right item was "
          "always in the top 5 for SigLIP. The ranking module then orders the shortlist. If the owner gave a photo, its "
          "DINOv2 similarity to each candidate is added and the top 10 receive the same-object check. The ten best results "
          "are returned as cards."),
    ("fig", "fig4_3_search_flow.png", "Flowchart of the search and retrieval module", "fig:search", 5.6),
    ("h3", "Same-Object Verification Module"),
    ("p", "This module implements the check of Section 2.2.4. For each of the top 10 candidates it cuts the object out of "
          "the owner's photo and the finder's private original with U2-Net small, finds DISK keypoints in each (photos "
          "resized to 640 pixels on the longer side), matches them with LightGlue and counts the MAGSAC inliers. If the U2-Net "
          "mask covers less than 1% or more than 97% of the photo, the whole photo is kept, because the cut-out has probably "
          "failed. A candidate with at least 100 inliers is labelled \"Same object as your photo\" and moved to the top; "
          "candidates below the threshold keep their order. The background cut-out was added after a failure found in "
          "testing: two photos of different bottles taken on the same blanket shared 143 inliers, almost all on the "
          "blanket's pattern. With the cut-out, the wrong pair dropped to 15 inliers."),
    ("h3", "Ranking Module"),
    ("p", "For every shortlisted item, the ranking module computes the seven clues listed in Table [#tab:features]. The "
          "category and place distances use Equation [#eq:tree] on the two trees and are divided by their largest possible "
          "value so that they lie between 0 and 1. A clue that the owner did not give, for example the place, is set to a "
          "neutral value."),
    ("tab", "Ranking clues computed for each candidate", "tab:features", ["Clue", "Meaning"],
     [["text_image_sim", "SigLIP cosine similarity between the description and the photo"],
      ["tis_gap", "Difference between this similarity and the best similarity for the same search"],
      ["tis_rank", "Position of the item when sorted by similarity"],
      ["category_dist", "Tree distance between the owner's category and the item's category (0 to 1)"],
      ["location_dist", "Tree distance between the owner's place and the place where it was found (0 to 1)"],
      ["time_gap_h", "Hours between the time it was lost and the time it was found"],
      ["colour_match", "Probability of the owner's stated colour in the photo's colour probabilities"]],
     [1.6, 4.8]),
    ("p", "The LightGBM LambdaRank model (Section 2.2.6) turns the clues into one score. It is trained on searches built from "
          "the owner descriptions of the training items, where the right item is known, with a learning rate of 0.05, at most "
          "7 leaves per tree, and early stopping after 40 rounds without improvement in nDCG@5 on the validation items. When "
          "a description has no place or time, a realistic one is simulated: with probability 0.35 the owner names another "
          "floor of the same building. Equal scores are broken by the text-image similarity, because many items can fall "
          "into the same leaf of a small tree. When the owner also gives a photo, the ranker was not trained for that case, "
          "so its score r_i and the DINOv2 similarity p_i are standardised and added with equal weight:"),
    ("eq", "f_i=z(r_i )+z(p_i ),  z(v)=(v−μ_v)/σ_v", "eq:fuse"),
    ("p", "where μ_v and σ_v are the mean and standard deviation over the shortlist."),
    ("h3", "Category Classification Module"),
    ("p", "The classifier labels the category of every found photo so that the finder does not have to choose it. Its "
          "design is shown in Fig. [#fig:net]. The input is the SigLIP photo vector joined with the DINOv2 vector, 1536 "
          "numbers in total. One hidden layer of 256 units with GELU activation is followed by an output layer with one unit "
          "per leaf category (39). Dropout of 0.1 is applied to the input and 0.3 to the hidden layer. The network is "
          "trained with the soft-target loss of Equation [#eq:loss] using AdamW with a learning rate of 0.001 and weight decay "
          "of 0.01, for up to 400 epochs, stopping when the validation loss has not improved for 8 checks after epoch 100. "
          "If the network's highest probability is below 0.35, the module falls back to zero-shot SigLIP, which compares the "
          "photo with the category names."),
    ("fig", "fig4_5_classifier_net.png", "Architecture of the hierarchy-aware category classifier", "fig:net", 6.2),
    ("h3", "Owner Verification Module"),
    ("p", "Every found item has a hidden question about a detail that the public photo does not show, for example \"What "
          "is written on the sticker?\". The claim module (Fig. [#fig:claim]) shows the question, receives the answer and "
          "scores it in two ways, keeping the better score."),
    ("bul", ["**Spelling score.** S_sp = (0.6 f + 0.4 m) κ, where f is the RapidFuzz token-set ratio between the answer and "
             "the stored answer, m is their MiniLM cosine similarity, and κ is the share of key words of the stored answer "
             "that appear in the answer, allowing small typing slips. Because of κ, \"red\" alone does not pass for "
             "\"white and red\".",
             "**Meaning score.** S_nli is the entailment probability given by the DeBERTa NLI model when it reads the question "
             "with the claimant's answer and the question with the stored answer."]),
    ("p", "To stop guessing, extra words that are close in meaning to a key word (MiniLM similarity of at least 0.4) count "
          "as competing guesses unless they replace a missing key word, and other unrelated words are allowed once and then "
          "cost 20% each. Words repeated from the question do not count. The final score is"),
    ("eq", "S=max⁡(S_sp,S_nli )⋅0.5^(n_c )⋅0.8^(max⁡(0,n_u−1))", "eq:owner"),
    ("p", "where n_c is the number of competing guesses and n_u the number of unrelated extra words. An answer passes if S "
          "≥ 0.75. Answers longer than 12 words are rejected, every attempt is recorded, and an item is locked after three "
          "wrong answers."),
    ("fig", "fig4_4_claim_flow.png", "Flowchart of the owner verification module", "fig:claim", 5.4),
    ("h3", "Duplicate Detection and Privacy Module"),
    ("p", "At upload time, the duplicate warning uses the DINOv2 similarity threshold of 0.85 described above. Offline, "
          "the module can also group all posts with k-means++ and choose K with the silhouette score (Section 2.2.9), which "
          "is used to measure how well duplicates can be found. The privacy part can blur faces (YuNet detector), printed "
          "text such as ID cards, and phone or laptop screens in the public copy of a photo. It is implemented but switched "
          "off, because the text detector also blurred keypads and labels that owners need to recognise their items."),
    ("h3", "Storage Module"),
    ("p", "The default store keeps four things in the work folder: found.json (one record per found item with its place, "
          "time, category, question, answer, photo paths, colour probabilities and status), claims.json (every claim "
          "attempt with its score), embeddings.npz (the SigLIP and DINOv2 vectors of all items) and the photos, split into "
          "public and private folders. The PostgreSQL store adds tables for embeddings, captions and claims to the schema of "
          "our earlier database project and uses the pgvector extension to shortlist items by cosine distance inside the "
          "database. Both stores offer the same functions, so the engine does not depend on which one is used."),
    ("h2", "Design of the Campus and Category Hierarchies"),
    ("p", "The category tree has a root, 8 top-level groups (Electronics, Bottles & containers, Bags, Documents & cards, "
          "Accessories, Clothing, Stationery & lab, Sports & misc.) and 39 leaf categories. The campus tree follows the RVCE "
          "map as campus > place > floor (Fig. [#fig:campus]). It has 31 places and 107 choices: 19 buildings with a ground "
          "floor and four upper floors (for example Admin Block, CSE Dept, Library, ISE and Aerospace, Krishna Hostel), six "
          "single-storey places with a ground floor only (such as Thoda Aur Canteen, Mingos Canteen and the Security Cabin), "
          "and six outdoor areas with one open area each (such as the Main Entrance, Parking and the Football & Cricket "
          "Ground). With this design, two points on the same floor are 0 steps apart, two floors of one building 2 steps "
          "apart and two different places 4 steps apart."),
    ("fig", "fig4_6_campus_tree.png", "Part of the RVCE campus tree used for place distances", "fig:campus", 6.0),
]))

CHAPTERS.append(("Implementation of SmartFind", [
    ("p", "This chapter explains the choice of language and platform, and how the main modules were implemented. The "
          "project has about 3,100 lines of Python in the engine, the API server and the web page."),
    ("h2", "Programming Language Selection"),
    ("p", "Python was chosen for the whole project. The pre-trained models used by SmartFind (SigLIP, DINOv2, MiniLM, "
          "DeBERTa, SmolVLM, DISK and LightGlue) are all published for PyTorch and the Hugging Face libraries, which are "
          "Python-first. Python also has mature libraries for every other part: LightGBM and scikit-learn for classical "
          "machine learning, OpenCV for geometry, FastAPI for the server and Streamlit for the web page. Using one language "
          "for training, experiments and the application means that the same code computes features during training and in "
          "the live system, which avoids a common source of bugs. The project uses Python type hints and dataclasses to "
          "keep the code readable."),
    ("h2", "Platform Selection"),
    ("bul", ["**PyTorch** [@pytorch] runs every neural network on the CPU. Models are loaded once and run in inference mode "
             "without gradients, which keeps memory low.",
             "**Hugging Face Transformers** [@hftransformers] and **sentence-transformers** download and run the pre-trained "
             "models with a few lines of code.",
             "**Kornia** [@kornia] provides DISK and LightGlue in PyTorch, and **OpenCV** provides MAGSAC and RANSAC.",
             "**ONNX Runtime** runs the small U2-Net cut-out model (4.6 MB) quickly on the CPU.",
             "**LightGBM** trains the LambdaRank ranker in seconds and saves it as a small text file.",
             "**FastAPI** was chosen for the server because it checks request fields automatically and handles file uploads "
             "well; **Uvicorn** runs it.",
             "**Streamlit** was chosen for the web page because it lets us build forms, photo cards and dialogs in Python "
             "without writing JavaScript; a custom theme gives it campus colours.",
             "**Windows 11 on a laptop CPU** is the target platform, because that is what students and a department office "
             "have. No step needs a GPU; fine-tuning, which benefits from one, has a ready Google Colab notebook."]),
    ("h2", "Implementation of the Modules"),
    ("p", "The engine is a Python package with one file per module. Table [#tab:files] lists the main files."),
    ("tab", "Main source files", "tab:files", ["File", "What it does"],
     [["smartfind/pipeline.py", "The engine: upload, search and claim, joining all modules"],
      ["smartfind/encoders.py", "SigLIP / CLIP, DINOv2 and MiniLM encoders with an embedding cache"],
      ["smartfind/cutout.py", "U2-Net object cut-out"],
      ["smartfind/keypoints.py", "DISK + LightGlue matching and MAGSAC inlier count, with a keypoint cache"],
      ["smartfind/features.py", "The seven ranking clues for every (search, item) pair"],
      ["smartfind/ranker.py", "Hand-set scorer, logistic regression and LightGBM LambdaRank"],
      ["smartfind/classifier.py", "Hierarchy-aware and flat MLP classifiers and baselines"],
      ["smartfind/verify.py", "Owner check: spelling score, NLI score and guess penalties"],
      ["smartfind/taxonomy.py", "Category and campus trees and tree distance"],
      ["smartfind/dataset.py", "Loading and checking the data, item-level split"],
      ["smartfind/store.py", "Local file store and PostgreSQL + pgvector store"],
      ["smartfind/experiments.py", "The six experiments; result tables in Markdown and JSON"],
      ["api/main.py, ui/app.py", "FastAPI server and Streamlit web page"]],
     [1.95, 4.45]),
    ("h3", "Search"),
    ("p", "Listing [#lst:search] shows the core of the search function. It shortlists by cosine similarity, ranks with "
          "LambdaRank and the tie-break, blends in the photo similarity when there is a photo, and moves confirmed "
          "same-object matches to the top."),
    ("code", "Core of the search function (smartfind/pipeline.py, shortened)", "lst:search",
     "q_clip = self.clip.encode_texts([text])[0]\n"
     "K = min(self.cfg[\"retrieval\"][\"shortlist_k\"], len(recs))          # 50\n"
     "idx = list(np.argsort(-(clips @ q_clip))[:K])                     # 1) shortlist by meaning\n"
     "...\n"
     "X = build_features(q, q_clip, ..., gal, self.cat_tree, self.loc_tree, ...)\n"
     "scores = with_tie_break(self.ranker.score(X), X)                  # 2) LambdaRank\n"
     "if dino_sim is not None:                                          # owner gave a photo\n"
     "    z = lambda v: (v - v.mean()) / (v.std() + 1e-9)\n"
     "    scores = z(scores) + z(dino_sim)\n"
     "order = list(np.argsort(-scores))\n"
     "if photo is not None:                                             # 3) same-object check\n"
     "    for i in order[: self.cfg[\"retrieval\"][\"rerank_top\"]]:       # top 10\n"
     "        same[i] = m.inliers(photo, recs[i][\"original_image\"])\n"
     "    thr = self.cfg[\"retrieval\"][\"same_object_inliers\"]          # 100\n"
     "    order = sorted(order, key=lambda i: (-(same.get(i, 0) >= thr), ..., -scores[i]))"),
    ("h3", "Same-Object Check"),
    ("p", "Listing [#lst:inliers] shows how the inliers are counted. Keypoints and descriptors are cached on disk, so each "
          "photo is processed only once. OpenCV 5's MAGSAC can raise an error on degenerate point sets, for example when all "
          "matches lie on a line, so the code falls back to plain RANSAC."),
    ("code", "Counting geometric inliers between two photos (smartfind/keypoints.py)", "lst:inliers",
     "def inliers(self, img_a, img_b) -> int:\n"
     "    ka, da, hwa = self._extract(img_a)          # cut-out + DISK, cached\n"
     "    kb, db, hwb = self._extract(img_b)\n"
     "    if len(ka) < 8 or len(kb) < 8:\n"
     "        return 0\n"
     "    _, idx = self.matcher(da, db, lafs_a, lafs_b, hw1=hwa, hw2=hwb)   # LightGlue\n"
     "    pa, pb = ka[idx[:, 0]].cpu().numpy(), kb[idx[:, 1]].cpu().numpy()\n"
     "    for method in (cv2.USAC_MAGSAC, cv2.FM_RANSAC):\n"
     "        try:\n"
     "            _, mask = cv2.findFundamentalMat(pa, pb, method, 1.0, 0.999, 10000)\n"
     "            return int(mask.sum()) if mask is not None else 0\n"
     "        except cv2.error:\n"
     "            continue\n"
     "    return 0"),
    ("h3", "Category Classifier"),
    ("p", "Listing [#lst:cls] shows the network and its loss. The soft targets for all 39 leaves are computed once from the "
          "tree distance matrix; the top-level probability is obtained by multiplying the leaf probabilities with a 0/1 "
          "matrix that maps each leaf to its group."),
    ("code", "Classifier network and hierarchy-aware loss (smartfind/classifier.py, shortened)", "lst:cls",
     "self.net = nn.Sequential(nn.Dropout(0.1), nn.Linear(1536, 256), nn.GELU(),\n"
     "                         nn.Dropout(0.3), nn.Linear(256, 39))\n"
     "dist = np.array([[tree.distance(a, b) for b in leaves] for a in leaves])\n"
     "self.soft = torch.softmax(torch.tensor(-1.5 * dist), dim=1)      # soft targets\n"
     "...\n"
     "logp = torch.log_softmax(logits, dim=1)\n"
     "loss = -(self.soft[yi] * logp).sum(1).mean()\n"
     "top_logp = torch.log(torch.softmax(logits, 1) @ self.top_matrix + 1e-9)\n"
     "loss = loss + 0.5 * nn.functional.nll_loss(top_logp, self.leaf_to_top[yi])"),
    ("h3", "Owner Check"),
    ("p", "Listing [#lst:owner] shows the scoring of an answer, which implements Equation [#eq:owner]. The meaning score is "
          "only computed when a key word was said differently or when nothing extra was added, so that the NLI model cannot "
          "rescue a list of guesses around a correct word."),
    ("code", "Scoring a claimant's answer (smartfind/verify.py, shortened)", "lst:owner",
     "keys = _key_words(st)\n"
     "missing = [w for w in keys if not _spelled(w, gt)]\n"
     "coverage = 1 - len(missing) / len(keys)\n"
     "fz = fuzz.token_set_ratio(g, s) / 100.0\n"
     "extras = [w for w in gt if w not in _GENERIC and w not in asked and not _spelled(w, st)]\n"
     "E = text_encoder.encode_texts([g, s] + extras + keys)\n"
     "spell = (0.6 * fz + 0.4 * float(E[0] @ E[1])) * coverage\n"
     "n_close = int(((E_extras @ E_keys.T).max(axis=1) >= 0.4).sum())\n"
     "n_comp = max(0, n_close - len(missing))\n"
     "n_unrelated = len(extras) - n_close\n"
     "meaning = entailment(question, given, stored) if (missing or n_unrelated == 0) else 0.0\n"
     "return max(spell, meaning) * (0.5 ** n_comp) * (0.8 ** max(0, n_unrelated - 1))"),
    ("h3", "API Server and Web Page"),
    ("p", "The FastAPI server creates the engine on the first request and keeps it in memory. Each endpoint converts the "
          "uploaded file to an image, calls one engine function and returns JSON. The image endpoint serves only the public "
          "copy, and the claim endpoint returns only whether the answer passed, never the stored answer. The Streamlit page "
          "has two tabs. \"I lost something\" has a description box, a folding section for place, time, category and photo, "
          "example searches, and result cards with a \"This is mine\" button that opens the claim dialog. \"I found "
          "something\" has the photo upload, the place and time, and an optional owner-check section for the close-up, "
          "question and answer. Screenshots are given in Appendix 1."),
    ("h2", "Configuration and Commands"),
    ("p", "All settings are kept in one YAML file. Table [#tab:config] lists the main settings used for the experiments "
          "and the demonstration."),
    ("tab", "Main configuration settings (config_stock.yaml)", "tab:config", ["Setting", "Value", "Meaning"],
     [["models.siglip", "google/siglip-base-patch16-224", "Text-photo model (retrieval_backbone: siglip)"],
      ["models.dinov2", "facebook/dinov2-small", "Look descriptor"],
      ["models.text_baseline", "all-MiniLM-L6-v2", "Sentence similarity and text-only baseline"],
      ["models.nli", "nli-deberta-v3-xsmall", "Meaning check of answers"],
      ["models.vlm", "SmolVLM-256M-Instruct", "Owner question writer"],
      ["models.keypoints", "disk", "Keypoint detector for LightGlue"],
      ["retrieval.shortlist_k", "50", "Shortlist size"],
      ["retrieval.rerank_top", "10", "Candidates given the same-object check"],
      ["retrieval.same_object_inliers", "100", "Inliers needed for \"same object\""],
      ["ranker.location_noise", "0.35", "Chance a simulated owner names another floor"],
      ["verification.accept_threshold", "0.75", "Owner check pass mark"],
      ["privacy.blur_*", "false", "Face, text and screen blurring switched off"],
      ["database.url", "empty", "Local file store (a PostgreSQL URL switches to pgvector)"]],
     [2.1, 2.35, 1.95]),
    ("p", "The command line (python -m smartfind) offers validate (check the data), finetune, exp1 to exp6 (the six "
          "experiments), blur, dedup, all (every experiment), summary (collect the result tables) and seed-app (load the "
          "dataset's photos as found posts for the demonstration)."),
    ("h2", "Testing"),
    ("p", "Twelve automatic tests written with pytest check the parts whose mistakes would be hard to see in the results: "
          "tree distance on both trees, Recall@K, MRR and nDCG on hand-worked examples, counting ties against the system, "
          "the item-level split, the owner check on correct answers, half answers, lists of guesses and answers that repeat "
          "words of the question, and the object cut-out on a test image. All 12 tests pass. The web application was also "
          "tested by hand with the demonstration script: uploading phone photos, searching in free words, searching with a "
          "second photo, and answering hidden questions correctly and wrongly until the item locked."),
]))

CHAPTERS.append(("Experimental Results and Analysis of SmartFind", [
    ("p", "This chapter defines the evaluation metrics, describes the dataset, and presents and analyses the results of the "
          "six experiments and the speed benchmark."),
    ("h2", "Evaluation Metrics"),
    ("p", "**Retrieval and ranking.** For a set of queries Q, where rank_q is the position of the right item for query q, "
          "Recall@K (R_K) is the share of queries whose right item is in the top K, where 𝕀[·] is 1 when the condition holds and 0 otherwise, and the mean reciprocal rank (MRR) rewards "
          "higher positions:"),
    ("eq", "R_K=1/|Q| ∑_(q∈Q)▒𝕀[rank_q≤K],  MRR=1/|Q| ∑_(q∈Q)▒1/rank_q", "eq:recall"),
    ("p", "nDCG@5 is computed with Equation [#eq:dcg]. Look-alike R@1 is R@1 counted only over items that belong to a "
          "look-alike group. Ties are counted against the system: if the right item has the same score as other items, it "
          "is placed below all of them. An early version counted ties in the system's favour, which made the ranker look "
          "perfect; this was found and corrected."),
    ("p", "**Classification.** Besides accuracy and top-level accuracy, we report hierarchical precision, recall and F1 "
          "[@hf1]. Let P̂ be the predicted category together with its ancestors and T̂ the true category with its ancestors "
          "(the root excluded). Then"),
    ("eq", "hP=|P̂∩T̂|/|P̂|,  hR=|P̂∩T̂|/|T̂|,  hF1=(2 hP hR)/(hP+hR)", "eq:hf1"),
    ("p", "so a near miss in the right group earns partial credit. We also report the mean tree distance between the "
          "predicted and the true category; lower is better."),
    ("p", "**Owner check.** The true acceptance rate (TAR) is the share of real owners whose answer is accepted, and the "
          "false acceptance rate (FAR) is the share of impostors whose answer is accepted. A good check has a high TAR and a "
          "FAR close to zero."),
    ("p", "**Duplicate detection.** A pair of posts is a duplicate if both show the same item. Pair precision is the share of "
          "pairs placed in the same group that really are duplicates, pair recall is the share of true duplicate pairs placed "
          "in the same group, and F1 is their harmonic mean. The adjusted Rand index (ARI) compares the whole grouping with "
          "the true one."),
    ("h2", "Experimental Dataset"),
    ("p", "Because the real campus dataset is still being collected, we built a demonstration set of 99 everyday items "
          "from 117 freely licensed photos on Wikimedia Commons, with every author and licence recorded. Seven items have two "
          "real photos of the same object. For the others, two changed copies of the photo stand in for further photos: a "
          "random crop, a rotation of up to 10 degrees, and a brightness, contrast and colour change between 0.75 and 1.25 "
          "times. This gives 291 images. Each item has two owner descriptions written in different words, a hidden question "
          "and answer, and an assigned campus place and time. Fig. [#fig:data] shows the number of items in each of the 16 "
          "categories that occur."),
    ("fig", "fig6_1_dataset.png", "Number of items per category in the demonstration set", "fig:data", 5.6),
    ("p", "Look-alike groups were included on purpose, because they are the hard case for any lost-and-found system: 53 "
          "of the 99 items belong to 11 groups, such as seven USB drives, six white chargers, six black wallets, six analogue "
          "watches and five dark backpacks. The data is split by item, as shown in Table [#tab:split], so that no photo of a "
          "test item is ever seen in training. The two synthetic datasets in the project (simple drawings of 150 items) were "
          "used only to test the code and to time it at full size; their accuracy is never reported."),
    ("tab", "Item-level split of the demonstration set", "tab:split", ["Split", "Items", "Photos", "Owner descriptions", "Used for"],
     [["Train", "53", "157", "106", "Training the ranker and the classifier"],
      ["Validation", "17", "48", "34", "Early stopping"],
      ["Test", "29", "86", "58", "All reported results"],
      ["Total", "99", "291", "198", "-"]],
     [1.0, 0.7, 0.75, 1.4, 2.55]),
    ("h2", "Performance Analysis"),
    ("h3", "Text-to-Photo Retrieval"),
    ("p", "Experiment 1 compares three ways of matching the 58 test descriptions against the photos of the 29 test items "
          "(Table [#tab:exp1], Fig. [#fig:exp1]). Text-only matching compares the description with the finder's short note "
          "using MiniLM, which is how our earlier database version and the text-based systems in Table [#tab:lit] work."),
    ("tab", "Text-to-photo retrieval on the test split (58 queries)", "tab:exp1",
     ["Method", "R@1", "R@5", "MRR", "nDCG@5", "Look-alike R@1"],
     [["Text only (MiniLM)", "0.759", "0.983", "0.874", "0.900", "0.725"],
      ["Zero-shot CLIP", "0.793", "1.000", "0.894", "0.921", "0.750"],
      ["**Zero-shot SigLIP**", "**0.931**", "**1.000**", "**0.966**", "**0.975**", "**0.900**"]],
     [1.9, 0.7, 0.7, 0.7, 0.85, 1.25]),
    ("fig", "fig6_2_retrieval.png", "Recall@1 of the three text-to-photo methods, over all test queries and over look-alike items", "fig:exp1", 5.4),
    ("p", "SigLIP is clearly the best. It puts the right item first for 93.1% of descriptions, 17.2 percentage points more "
          "than text-only matching and 13.8 more than CLIP, and it always has the right item in the top 5. The gap is "
          "largest where it matters: on look-alike items, SigLIP is right 90.0% of the time against 72.5% for text only. "
          "The reason is that text-only matching depends on the finder's few words, while SigLIP looks at the photo itself, "
          "where details such as a stripe or a logo are visible. The application therefore uses SigLIP."),
    ("h3", "Photo-to-Photo Retrieval and the Same-Object Check"),
    ("p", "Experiment 3 uses each test item's other photos as owner photos (57 queries) and searches the finders' photos "
          "(Table [#tab:exp3]). SigLIP's image vectors alone reach an R@1 of 0.947. Adding DINOv2 corrects every remaining "
          "error, and the LightGlue check keeps the perfect order. On the seven queries that use a real second photo, not an "
          "augmented copy, all methods with DINOv2 also reach 1.000."),
    ("tab", "Photo-to-photo retrieval on the test split (57 queries)", "tab:exp3",
     ["Method", "R@1", "R@5", "MRR", "Look-alike R@1"],
     [["SigLIP image-image", "0.947", "1.000", "0.974", "0.921"],
      ["+ DINOv2", "**1.000**", "**1.000**", "**1.000**", "**1.000**"],
      ["+ DINOv2 + LightGlue", "**1.000**", "**1.000**", "**1.000**", "**1.000**"],
      ["+ DINOv2, real photos only (7)", "1.000", "1.000", "1.000", "1.000"]],
     [2.4, 0.8, 0.8, 0.8, 1.3]),
    ("p", "Fig. [#fig:inl] shows the LightGlue inlier counts between each query and its top candidates. Same-object pairs "
          "have a median of 445 inliers and a middle half between 148 and 545, while no different-object pair exceeds 33, "
          "with a median of 8. The threshold of 100 therefore sits well inside the gap. The check takes about 7 s per query "
          "on the CPU, which is why it is applied only to the top 10. In a harder test with our own phone photos of bottles "
          "placed on different backgrounds, with the object cut out, different objects reached at most 75 inliers and 7 of "
          "18 same-object pairs passed the threshold. So the \"same object\" label is reliable when it is given, but it is "
          "not given to every true match, especially for shiny or transparent objects with few keypoints."),
    ("fig", "fig6_3_inliers.png", "LightGlue inliers between the query photo and the top candidates (box: middle half, white line: median, whiskers: minimum and maximum)", "fig:inl", 5.6),
    ("h3", "Ranking"),
    ("p", "Experiment 4 compares ranking methods on the 58 test queries (Table [#tab:exp4], Fig. [#fig:exp4])."),
    ("tab", "Ranking methods on the test split (58 queries)", "tab:exp4", ["Method", "R@1", "R@5", "MRR", "nDCG@5"],
     [["Similarity only", "0.931", "1.000", "0.966", "0.975"],
      ["Hand-set weights (earlier DBMS version)*", "1.000", "1.000", "1.000", "1.000"],
      ["Logistic regression*", "1.000", "1.000", "1.000", "1.000"],
      ["LambdaRank, as the app ranks", "0.948", "1.000", "0.974", "0.981"],
      ["LambdaRank, no tie-break", "0.810", "1.000", "0.905", "0.930"]],
     [2.9, 0.75, 0.75, 0.75, 0.85]),
    ("fig", "fig6_4_ranking.png", "Recall@1 of the ranking methods (* uses the simulated place and time clues)", "fig:exp4", 5.6),
    ("p", "LambdaRank, as used in the application with the tie-break, raises R@1 from 0.931 for similarity alone to "
          "0.948. Two warnings apply to this result. First, early stopping kept only one tree, and almost all of its "
          "decisions use the gap to the best similarity, so the model has learned little beyond SigLIP; without the "
          "tie-break its R@1 drops to 0.810, because many items fall into the same leaf and share a score. Second, the "
          "hand-set weights and logistic regression reach 1.000 only because the place and time clues are simulated in this "
          "set and are therefore easy to exploit. The ablation in Table [#tab:abl] confirms this: removing the colour clue "
          "lowers LambdaRank to 0.931, while removing the place, category or time clue changes nothing. The real value of "
          "the context clues can only be measured on real campus data. Ranking adds 0.26 s per query."),
    ("tab", "Feature ablation of LambdaRank (test split)", "tab:abl", ["Variant", "R@1", "MRR", "nDCG@5"],
     [["All clues", "0.948", "0.974", "0.981"],
      ["Without place", "0.948", "0.974", "0.981"],
      ["Without category", "0.948", "0.974", "0.981"],
      ["Without time", "0.948", "0.974", "0.981"],
      ["Without colour", "0.931", "0.966", "0.975"],
      ["Description only (no context clues)", "0.931", "0.966", "0.975"]],
     [3.0, 0.9, 0.9, 0.9]),
    ("h3", "Category Classifier"),
    ("p", "Experiment 5 labels the 86 test photos (Table [#tab:exp5], Fig. [#fig:exp5]). Both neural networks clearly beat "
          "zero-shot SigLIP, Naive Bayes and a decision tree trained on the same 1536 input numbers. The decision tree "
          "performs poorly because each split looks at one of 1536 numbers, which is a weak signal on its own; the networks "
          "combine all of them."),
    ("tab", "Category classification on the test split (86 photos)", "tab:exp5",
     ["Method", "Accuracy", "Top-level acc.", "hF1", "Mean tree dist."],
     [["Decision tree", "0.337", "0.547", "0.442", "2.233"],
      ["Naive Bayes", "0.651", "0.767", "0.709", "1.163"],
      ["Zero-shot SigLIP", "0.872", "0.907", "0.890", "0.442"],
      ["Flat MLP (cross-entropy)", "**0.930**", "**0.930**", "**0.930**", "**0.279**"],
      ["Hierarchy-aware MLP (used)", "0.907", "0.919", "0.913", "0.349"]],
     [2.1, 0.95, 1.2, 0.8, 1.35]),
    ("fig", "fig6_5_classifier.png", "Accuracy and hierarchical F1 of the category classifiers", "fig:exp5", 5.6),
    ("p", "The hierarchy-aware network reaches 0.907 accuracy, slightly below the flat network at 0.930; the difference is "
          "two photos out of 86. Its expected advantage, milder mistakes, could not be shown on this small set, where only "
          "16 of the 39 categories occur and most groups have one or two categories, so there are few near misses to make. "
          "We keep the hierarchy-aware model in the application because its design is meant for the full real dataset, and "
          "we will compare the two again on that data."),
    ("h3", "Owner Check"),
    ("p", "No real impostor answers have been collected yet, so Experiment 6 uses simulated answers: 46 owner answers are "
          "the stored answers with small slips, and 173 impostor answers are the answers of look-alike items, generic "
          "guesses, lists of several guesses that include the right one, and half answers. Table [#tab:exp6] and Fig. "
          "[#fig:exp6] show the effect of the threshold."),
    ("tab", "Owner check at different thresholds (simulated answers)", "tab:exp6",
     ["Threshold", "TAR (owners accepted)", "FAR (impostors accepted)"],
     [["0.50", "1.000", "0.023"], ["0.60", "0.978", "0.017"], ["0.70", "0.978", "0.012"],
      ["**0.75 (used)**", "**0.978**", "**0.006**"], ["0.80", "0.957", "0.006"], ["0.85", "0.913", "0.000"],
      ["0.90", "0.891", "0.000"]],
     [1.4, 2.2, 2.2]),
    ("fig", "fig6_6_owner.png", "True and false acceptance rates of the owner check against the acceptance threshold", "fig:exp6", 6.0),
    ("p", "At the chosen threshold of 0.75 the check accepts 97.8% of owners and 0.6% of impostors, which is one impostor "
          "answer out of 173. Raising the threshold to 0.85 would stop every impostor but would also turn away 8.7% of real "
          "owners, who would then have to go to the office. An earlier version that used only fuzzy matching and MiniLM "
          "similarity accepted 95.7% of owners but 12.1% of impostors, mainly because half answers and lists of guesses "
          "passed; the key-word coverage, the guess penalties and the NLI score reduced the false acceptance rate twenty "
          "times."),
    ("h3", "Duplicate Detection"),
    ("p", "With two posts for each of the 29 test items, k-means++ on the DINOv2 vectors finds duplicate pairs as shown in "
          "Table [#tab:dedup]. The silhouette score chose K = 26, close to the true 29, and the grouping finds 96.6% of the "
          "duplicate pairs. Its precision of 0.636 is lower because some look-alike items are grouped together; this is why "
          "the application only warns the finder instead of merging posts automatically."),
    ("tab", "Duplicate post detection with k-means++ (test items, two posts each)", "tab:dedup",
     ["Method", "Pair precision", "Pair recall", "Pair F1", "ARI"],
     [["K chosen by silhouette (K = 26)", "0.636", "0.966", "0.767", "0.762"],
      ["True K known (K = 29)", "0.771", "0.931", "0.844", "0.841"]],
     [2.45, 1.05, 0.95, 0.85, 0.7]),
    ("h3", "Speed and Resource Use"),
    ("p", "Fig. [#fig:lat] shows the time of each user action on the laptop after the models are loaded: a text search takes "
          "about 2 s, an upload about 4 s and a search with a photo about 7 s. The first action after start-up takes 35 to "
          "60 s while the models load. All three are within the non-functional requirements of Chapter 3."),
    ("fig", "fig6_7_latency.png", "Time per user action on the laptop CPU", "fig:lat", 5.6),
    ("p", "To check that the project is feasible without a GPU at the size of the planned real dataset, the full experiment "
          "plan was timed on a synthetic set of 150 items and 600 photos (Fig. [#fig:bench]). The slowest step, the "
          "LightGlue check for every test query, takes 16 minutes; everything together takes under an hour and never uses "
          "more than 5.2 GB of RAM."),
    ("fig", "fig6_8_benchmark.png", "Time and peak memory of each experiment on 150 items and 600 photos", "fig:bench", 6.2),
    ("h3", "Comparison with Existing Work"),
    ("p", "The published campus systems in Table [#tab:lit] do not report ranking metrics, so their numbers cannot be "
          "compared directly with ours, and the AI-based systems [@c_sbert,lostnet] were evaluated on other datasets and with "
          "pair accuracy rather than ranked lists. The fairest comparison is with the method they share: text matching of "
          "the owner's words against the finder's report. On our test set this approach puts the right item first 75.9% of "
          "the time, and only 72.5% for look-alike items. SmartFind reaches 93.1% and 90.0%, adds a same-object check that no "
          "existing system has, labels categories automatically with 90.7% accuracy, and replaces manual claim approval with "
          "a check that accepts 97.8% of owners and 0.6% of impostors, while running on a laptop CPU."),
]))

CHAPTERS.append(("Conclusion and Future Enhancement", [
    ("p", "SmartFind shows that the three problems of campus lost and found, different words, look-alike items and false "
          "claims, can be addressed with AI models that run on an ordinary laptop. This chapter discusses the limitations of "
          "the current work, the planned enhancements and a summary."),
    ("h2", "Limitations of the Project"),
    ("bul", ["**Demonstration data.** The results are measured on 99 items built from stock photos, with written "
             "descriptions and assigned places and times. They show that the system works, but they are not final numbers "
             "for a real campus. In particular the value of the place, time and category clues for ranking could not be "
             "measured, because these clues are simulated.",
             "**Small ranker.** Early stopping kept a single tree, so the learned ranker adds little beyond SigLIP on this set.",
             "**Owner check tested on simulated answers.** Real owners and real impostors may answer differently.",
             "**Transparent and shiny objects.** Clear bottles and polished metal give few keypoints, so they rarely receive "
             "the \"same object\" label and are ranked by look and text instead.",
             "**No reasoning about missing details.** The system cannot conclude that a bottle is not the owner's because it "
             "has no sticker; a small sticker is only a small difference in the image vectors.",
             "**Not fine-tuned.** Contrastive fine-tuning of SigLIP with look-alike items as hard negatives is implemented but "
             "needs a GPU for a full run and was not used for the results.",
             "**Blurring switched off, database not tested at scale.** Automatic blurring of faces, ID cards and screens is off "
             "because the text detector also blurred keypads and labels, and the PostgreSQL + pgvector store has not been "
             "tested with many users."]),
    ("h2", "Future Enhancements"),
    ("bul", ["**Collect a real campus dataset** of 100 to 200 items with 3 to 5 photos each, look-alike groups, "
             "descriptions written by different classmates, and real places and times, and repeat all experiments on it.",
             "**Collect real owner and impostor answers** from classmates to measure the owner check properly.",
             "**Fine-tune SigLIP** on campus photos with hard negatives on a free cloud GPU, using the notebook already written.",
             "**Better ranking data**: with real context clues and more queries, train a deeper LambdaRank model and measure "
             "the value of place and time.",
             "**A better text detector** so that blurring of ID cards and screens can be switched back on safely.",
             "**Deployment**: run the server with the PostgreSQL store on a campus machine, add college login, and send e-mail "
             "or app notifications when a new found item matches a saved search.",
             "**A mobile application** that uses the same API, so finders can post an item in a few seconds."]),
    ("h2", "Summary"),
    ("p", "We designed, built and evaluated SmartFind, a hierarchy-aware multimodal lost-and-found system for RV College "
          "of Engineering. It matches an owner's words to finders' photos with SigLIP, compares photos with DINOv2, confirms "
          "the same physical object with U2-Net, DISK, LightGlue and a geometric check, ranks candidates with LightGBM "
          "LambdaRank using tree distances on the category and campus trees, labels categories with a hierarchy-aware neural "
          "network, and checks ownership with a hidden-detail question scored by spelling and by meaning. On a public "
          "demonstration set it ranks the right item first for 93.1% of descriptions against 75.9% for text-only matching, "
          "reaches 1.000 Recall@1 for photo queries, separates same and different objects with a clear gap in keypoint "
          "matches, labels 90.7% of photos correctly, and accepts 97.8% of owners and 0.6% of impostors, all on a laptop CPU "
          "within a few seconds per action. The project gave us practical experience with vision-language models, "
          "self-supervised features, geometric verification, learning to rank, hierarchical classification, natural "
          "language inference and careful evaluation, and it gives our campus a working basis for a better lost-and-found "
          "service."),
]))

APPENDIX1 = [
    ("p", "The screenshots below show the SmartFind web page running on the laptop with the demonstration data."),
    # screenshots are appended by build_report.py from report/screens/*.png with these captions
]
SCREENSHOTS = [
    ("s1_home.jpg", "Home screen with the \"I lost something\" panel and example searches"),
    ("s2_results.jpg", "Search results for \"lost my big blue hiking bag with lots of black straps and buckles\""),
    ("s3_lookalike.jpg", "Look-alike items: the black wallet with a blue stripe is ranked above the other black wallets"),
    ("s4_photo.jpg", "Search with a second photo: the closest match is marked \"Same object as your photo (684 points match)\""),
    ("s5_claim.jpg", "Owner check: the hidden question shown after \"This is mine\""),
    ("s5b_claim_ok.jpg", "Owner check: result after a correct answer"),
    ("s6_found.jpg", "The \"I found something\" panel for finders, with the optional owner check"),
]
APPENDIX1_TABLE = ("Look-alike groups in the demonstration set", "tab:groups", ["Group", "Items"],
                   [["USB drives", "7"], ["White chargers", "6"], ["Black wallets", "6"], ["Analogue watches", "6"],
                    ["Dark backpacks", "5"], ["Black headphones", "5"], ["Scientific calculators", "4"], ["Dark caps", "4"],
                    ["Camera batteries", "4"], ["White earbud cases", "3"], ["Thin metal spectacles", "3"],
                    ["Total in groups", "53 of 99"]], [3.0, 1.5])

APPENDIX2 = [
    ("p", "A research paper based on this project has been prepared in the IEEE conference format:"),
    ("p", "**Title:** " + TITLE),
    ("p", "**Authors:** Siddharodh Punneshetty (1RV24CS272), Shreyas S V (1RV24CS268), Srujan Nayak (1RV24CS289) and "
          "Dr. Suma B (Associate Professor), RV College of Engineering, Bengaluru."),
    ("p", "**Format:** IEEE conference template (IEEEtran), 5 pages, 3 figures, 5 tables, 21 references."),
    ("p", "**Status:** prepared; not yet submitted to a conference or journal."),
    ("p", "The paper presents the system design, the methods and the results reported in Chapters 4 and 6 of this report."),
]
