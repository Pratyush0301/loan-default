# Columns by group

Generated from `config/bondora.yaml`. No official data dictionary exists
for this file; groups are my judgement of when each field is known.

## application (43): model inputs (Milestone 2 chooses)

NewCreditCustomer, ApplicationSignedHour, ApplicationSignedWeekday, VerificationType, LanguageCode, Country, AppliedAmount, Amount, LoanDuration, MonthlyPayment, UseOfLoan, Education, MaritalStatus, NrOfDependants, EmploymentStatus, EmploymentDurationCurrentEmployer, EmploymentPosition, WorkExperience, OccupationArea, HomeOwnershipType, IncomeFromPrincipalEmployer, IncomeFromPension, IncomeFromFamilyAllowance, IncomeFromSocialWelfare, IncomeFromLeavePay, IncomeFromChildSupport, IncomeOther, IncomeTotal, ExistingLiabilities, LiabilitiesTotal, RefinanceLiabilities, DebtToIncome, FreeCash, MonthlyPaymentDay, NoOfPreviousLoansBeforeLoan, AmountOfPreviousLoansBeforeLoan, PreviousRepaymentsBeforeLoan, PreviousEarlyRepaymentsBefoleLoan, PreviousEarlyRepaymentsCountBeforeLoan, CreditScoreEsMicroL, CreditScoreEsEquifaxRisk, CreditScoreFiAsiakasTietoRiskGrade, CreditScoreEeMini

## after_issue (32): excluded: happened after issue

ContractEndDate, FirstPaymentDate, MaturityDate_Original, MaturityDate_Last, ActiveScheduleFirstPaymentReached, PlannedPrincipalTillDate, PlannedInterestTillDate, LastPaymentOn, CurrentDebtDaysPrimary, DebtOccuredOn, CurrentDebtDaysSecondary, DebtOccuredOnForSecondary, PrincipalOverdueBySchedule, Status, Restructured, ActiveLateCategory, WorseLateCategory, PrincipalPaymentsMade, InterestAndPenaltyPaymentsMade, PrincipalWriteOffs, InterestAndPenaltyWriteOffs, PrincipalBalance, InterestAndPenaltyBalance, GracePeriodStart, GracePeriodEnd, NextPaymentDate, NextPaymentNr, NrOfScheduledPayments, ReScheduledOn, PrincipalDebtServicingCost, InterestAndPenaltyDebtServicingCost, ActiveLateLastPaymentCategory

## lender_model (12): benchmarks only

Interest, Rating, Rating_V0, Rating_V1, Rating_V2, EL_V0, EL_V1, ExpectedLoss, LossGivenDefault, ExpectedReturn, ProbabilityOfDefault, ModelVersion

## loss (8): loss given default only (Milestone 4)

EAD1, EAD2, PrincipalRecovery, InterestRecovery, RecoveryStage, StageActiveSince, PlannedPrincipalPostDefault, PlannedInterestPostDefault

## not_at_decision (6): excluded: investor funding, after the approval decision

ListedOnUTC, BiddingStartedOn, BidsPortfolioManager, BidsApi, BidsManual, LoanApplicationStartedDate

## identifiers_dropped (5): dropped, not stored

LoanNumber, UserName, DateOfBirth, City, County

## protected (2): fairness checks

Age, Gender

## id (1): key

LoanId

## snapshot (1): date of the file

ReportAsOfEOD

## issue_date (1): date

LoanDate

## outcome (1): target date

DefaultDate
