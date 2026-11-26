import type { Patient, PatientInput } from '../../types/patients'
import { Button } from '../../components/ui/Button'
import { Field, Modal } from '../../components/ui/Workspace'
import styles from '../../components/ui/Workspace.module.css'
import type { ReactNode } from 'react'

export function PatientEditor({ patient, close, submit, pending, error }: {
  patient: Patient | 'new'; close: () => void; submit: (input: PatientInput) => void; pending: boolean; error: ReactNode
}) {
  const initial = patient === 'new' ? undefined : patient
  return <Modal title={initial ? `Modifier ${initial.id}` : 'Créer un dossier administratif'} close={close}>
    {error}
    <form className={styles.stack} onSubmit={event => {
      event.preventDefault()
      const data = new FormData(event.currentTarget)
      const field = (name: string) => String(data.get(name)).trim()
      submit({ firstName: field('firstName'), lastName: field('lastName'), birthDate: field('birthDate'), sex: field('sex'), information: field('information') })
    }}>
      <div className={styles.grid}>
        <Field label="Prénom"><input name="firstName" defaultValue={initial?.firstName} required maxLength={80} /></Field>
        <Field label="Nom"><input name="lastName" defaultValue={initial?.lastName} required maxLength={80} /></Field>
        <Field label="Date de naissance"><input name="birthDate" type="date" defaultValue={initial?.birthDate} min="1900-01-01" max={new Date().toISOString().slice(0, 10)} required /></Field>
        <Field label="Sexe"><select name="sex" defaultValue={initial?.sex ?? ''} required>
          <option value="">Choisir</option><option>Féminin</option><option>Masculin</option><option>Autre</option><option>Non renseigné</option>
        </select></Field>
      </div>
      <Field label="Informations administratives"><textarea name="information" defaultValue={initial?.information} maxLength={1000} /></Field>
      <Button type="submit" disabled={pending}>Enregistrer le dossier</Button>
    </form>
  </Modal>
}
