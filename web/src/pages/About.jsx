export default function About() {
  return (
    <>
      <h1>Limits, method and licence</h1>
      <h2>What was built</h2>
      <ul className="text">
        <li><strong>Target:</strong> default within 12 months of the loan being issued. The data has no definition; defaults are dated a median 77 days after arrears begin, consistent with a 60+ day rule.</li>
        <li><strong>Model:</strong> a points-style logistic regression on 26 application-time facts (numbers cut into 8 bands). Age, gender, language and marital status are not inputs. Each score comes with additive reasons.</li>
        <li><strong>Splits by time:</strong> trained on loans issued 2014–2017, tuned on 2016 and 2017 in turn, tested once on 2018. A flexible challenger (gradient boosting) had to beat it by a pre-set margin in both validation years and did not.</li>
        <li><strong>Loss given default</strong> is not modelled: recoveries were still arriving after five years, so the cutoff page uses a user-set figure.</li>
      </ul>
      <h2>Known limits</h2>
      <ul className="text">
        <li>One lender with high default rates and mostly small unsecured loans; results do not transfer to banks, mortgages or other countries.</li>
        <li>Data ends in January 2020. The model needed its overall level corrected as default rates drifted, and ten inputs carried no information from 2018 on.</li>
        <li>Ranking inside a single country is weak (AUC 0.54–0.59 in 2018), most of the model's skill is separating countries and loan types.</li>
        <li>The scorecard ranks below the lender's own default estimate; it is not better than what the lender already had.</li>
        <li>The scorer takes typed-in values only. Declines can differ by gender within a country even with equal default rates; this is documented, not fixed.</li>
        <li>Not tested for production use: no legal, fair-lending or model-risk review, and none of this is advice.</li>
      </ul>
      <h2>Data and licence</h2>
      <p>Loan data published by Bondora, an Estonian peer-to-peer lender, read from a copy on IEEE DataPort (labelled CC BY 4.0 by the uploader; Bondora's own rights are not clear). To stay on the safe side, this site shows only aggregates and a typed-in scorer, never loan records. Credit: Bondora; IEEE DataPort. Non-commercial research demonstration.</p>
      <p className="muted">An India version using the same code with a different column map is planned.</p>
    </>
  );
}
