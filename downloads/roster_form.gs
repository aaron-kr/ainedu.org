/**
 * Roster form: one Google Form per class for week 1-2, so every tool can match students to their accounts.
 *
 * Asks for: student number, name as on the school roster, the name to call them, GitHub username,
 * Classroom e-mail (if not the account they sign in with), KakaoTalk name in the class chat, and that they
 * read the absence rule. The Google account e-mail is collected automatically.
 *
 * Use (once per term):
 *   1. Open https://script.google.com -> New project, paste this file, edit CLASSES below.
 *   2. Run makeRosterForms (allow access when asked). The log lists each form's link and its response sheet.
 *   3. Post the form link in Classroom / KakaoTalk in week 1 and again in week 2.
 *   4. In the attendance sheet, put =IMPORTRANGE("response sheet URL","Form Responses 1!A1:I300") in Form!A1 (or paste the
 *      responses there). The Roster tab then shows who is missing and what to fix.
 *
 * The answer columns are in a fixed order (A Timestamp, B Email, C Student number, D Name, E Call me,
 * F GitHub, G Classroom e-mail, H KakaoTalk, I Absence rule): the attendance template reads them by position.
 * Do not reorder the questions. Adding questions at the end is fine.
 */
var CLASSES = [
  // { name: 'Course name (section)', term: '2027-1', idDigits: '8,10', absence: '1/4 of class hours = F' },
  { name: 'Example course', term: '2027-1', idDigits: '6,12', absence: '1/4 of class hours = F' }
];

function makeRosterForms() {
  CLASSES.forEach(function (c) {
    var title = 'Roster · ' + c.name + ' · ' + c.term;
    var form = FormApp.create(title)
      .setDescription('Please fill this in during week 1 or 2. It links your student number to your accounts, so your work is ' +
        'counted for you. Takes 2 minutes. · 1–2주차에 작성해 주세요. 학번과 계정을 연결해 과제가 정확히 반영됩니다.')
      .setCollectEmail(true)
      .setAllowResponseEdits(true)
      .setLimitOneResponsePerUser(false)
      .setConfirmationMessage('Thank you! You can edit your answer with the link in your receipt. · 감사합니다.');
    var digits = String(c.idDigits || '6,12');

    form.addTextItem().setTitle('Student number · 학번').setRequired(true)
      .setHelpText('Digits only, as on the school roster.')
      .setValidation(FormApp.createTextValidation().requireTextMatchesPattern('^[0-9]{' + digits + '}$')
        .setHelpText('Digits only (' + digits.replace(',', '–') + ' digits).').build());
    form.addTextItem().setTitle('Name as on the school roster · 학교 명단 이름').setRequired(true)
      .setHelpText('Exactly as the university writes it (passport spelling).');
    form.addTextItem().setTitle('Name you want me to use · 불러 줄 이름').setRequired(false);
    form.addTextItem().setTitle('GitHub username · 깃허브 아이디').setRequired(true)
      .setHelpText('Only the username, e.g. octocat. Not the URL, not your e-mail. No account yet? Make one at github.com first. ' +
        'Use this one account all term: if you lose access, tell me before you make a new one.')
      .setValidation(FormApp.createTextValidation()
        .requireTextMatchesPattern('^[A-Za-z0-9][A-Za-z0-9-]{0,38}$')
        .setHelpText('Username only: letters, numbers and hyphens (no @, no github.com/).').build());
    form.addTextItem().setTitle('Classroom e-mail, if different · 클래스룸 이메일').setRequired(false)
      .setHelpText('Leave empty if you use the account you are signed in with now for Google Classroom.')
      .setValidation(FormApp.createTextValidation().requireTextIsEmail().build());
    form.addTextItem().setTitle('KakaoTalk name in the class chat · 카카오톡 이름').setRequired(true)
      .setHelpText('The name the class open chat shows for you.');
    form.addCheckboxItem().setTitle('Absence rule · 결석 규정').setRequired(true)
      .setChoiceValues(['I read it: ' + (c.absence || '1/4 of class hours = F') + ' · 확인했습니다']);

    var ss = SpreadsheetApp.create(title + ' (responses)');
    form.setDestination(FormApp.DestinationType.SPREADSHEET, ss.getId());
    Logger.log(c.name + '\n  form:      ' + form.getPublishedUrl() + '\n  edit:      ' + form.getEditUrl() + '\n  responses: ' + ss.getUrl());
  });
}
