
cipher = """VMA ZPXPV JPGEAVYVYPU ZAOHYZAT ANJM VANG VP XHYDT N GNJMYUA VMNV JPHDT JDYGX KVNYZK XAFPZA VMA YURAUVYPU PF JDPJBK EAPEDA GANKHZAT VYGA SYVM KNUT SNVAZ NUT KMNTPSK ZAJWJDYUL PUA NDHGYUHG JNU KNRAK AUPHLM AUAZLW VP ZHU N VADARYKYPU FPZ KARAZND MPHZK VMA GNZBAV KADDK FZAKM FZHYV FZPG VMA RNDDAW ARAZW FZYTNW GPZUYUL KJYAUVYKVK KVHTWYUL VMA TAAE PJANU MNRA FPHUT NUYGNDK VMNV GNBA VMAYZ PSU DYLMV YU VPVND TNZBUAKK VMA UAS XYJWJDA ENVM JPUUAJVK VMA VZNYU KVNVYPU SYVM VMA HUYRAZKYVW JNGEHK VMA FYZA TAENZVGAUV RYKYVAT VMA KJMPPD VP VANJM JMYDTZAU MPS VP DANRA N XHYDTYUL KNFADW MPUAW UARAZ KEPYDK XAJNHKA XAAK ZAGPRA GPKV PF VMA SNVAZ XAFPZA VMAW KAND VMA MPUAWJPGX ENEAZ SNK PUJA KP AIEAUKYRA VMNV GPUBK KJZNEAT PDT ENLAK JDANU YU PZTAZ VP SZYVA PU VMAG NLNYU ANZDW JPGEHVAZK FYDDAT AUVYZA ZPPGK NUT SAZA DAKK EPSAZFHD VMNU N GPTAZU JNDJHDNVPZ VMA PDT GNE KMPSAT ZPNTK VMNV UP DPULAZ AIYKVAT NUT RYDDNLAK VMNV MNT XAAU NXNUTPUAT VMA EYDPV NUUPHUJAT VMNV SA SPHDT DNUT ANZDW XAJNHKA PF N KV
    
# 1: VMA חוזר כמילה בת שלוש אותיות ומתאים ל-THE.
# לכן V=T, M=H, A=E.
#  2: VP מופיע כמילה בת שתי אותיות ומתאים ל-TO; לכן P=O.
#  3: NUT מתאים ל-AND; לכן N=A, U=N, T=D.
#  4: SYVM מתאים ל-WITH; לכן S=W, Y=I (V ו-M כבר ידועות).
# החלטה 5: רצף המילים ... JDPJBK EAPEDA GANKHZAT VYGA SYVM KNUT SNVAZ NUT KMNTPSK
# מתאים ל-CLOCKS PEOPLE MEASURED TIME WITH SAND WATER AND SHADOWS.
# ממנו מתקבלות J=C, D=L, B=K, K=S (סיומת CLOCKS), E=P, G=M, Z=R, H=U.
#  6: מילים ברורות בהמשך כמו BUILD, FRESH ו-VALLEY מאמתות X=B, F=F, O=Q.
# החלטה 7: INVENTION, ENERGY ו-RECYCLING מאמתות R=V, W=Y, L=G, I=X.
# עשיתי בעיקר ניסוי וטעיה ולכן אין לי את ההסברים הכי טובים.
mapping = {
    "V": "T", "M": "H", "A": "E", "K": "S", "P": "O", "N": "A", "U": "N", "T": "D",
    "S": "W", "Y": "I", "J": "C", "D": "L", "B": "K", "E": "P", "G": "M",
    "Z": "R", "H": "U", "X": "B", "F": "F", "O": "Q", "R": "V", "W": "Y",
    "L": "G", "I": "X"
}

# בדיקה: בצופן החלפה תקין, שתי אותיות צופן שונות אינן מקבלות אותה אות מקור.
assert len(mapping) == len(set(mapping.values()))

# maketrans ו-translate מחליפים אותיות בלבד ומשאירים רווחים וסימני פיסוק ללא שינוי.
result = cipher.translate(str.maketrans(mapping))
print("הטקסט המפוענח:")
print(result)
